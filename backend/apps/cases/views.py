"""Case API views."""

from django.contrib.postgres.search import SearchQuery
from django.db import models, transaction
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.cases.filters import CaseFilter
from apps.cases.models import Case
from apps.cases.serializers import (
    CaseAssignSerializer,
    CaseCreateSerializer,
    CaseDispatchSerializer,
    CaseFeedbackSerializer,
    CaseSerializer,
    CaseTransitionSerializer,
)
from apps.cases.services import CaseService, SubmissionValidator
from apps.reports.services import ReportService
from apps.users.models import User
from apps.permissions.permissions import (
    CanCreateCase,
    CanClaimCase,
    CanAssignCase,
    CanApproveSubmission,
    CanCompleteCase,
    CanDeliverCase,
    CanReopenCase,
)


@method_decorator(csrf_exempt, name='dispatch')
class CaseViewSet(viewsets.ModelViewSet):
    """Case CRUD + transition operations."""

    permission_classes = [IsAuthenticated]
    filterset_class = CaseFilter
    search_fields = ['case_id', 'subject_name', 'subject_email', 'subject_phone', 'verification_type__name']

    def get_permissions(self):
        """
        Instantiates and returns the list of permissions that this view requires.
        """
        if self.action == 'create':
            return [IsAuthenticated(), CanCreateCase()]
        if self.action == 'assign':
            return [IsAuthenticated(), CanAssignCase()]
        if self.action == 'claim_case':
            return [IsAuthenticated(), CanClaimCase()]
        if self.action == 'transition':
            # Detailed transition permissions handled in transition method
            return [IsAuthenticated()]
        return [permission() for permission in self.permission_classes]

    def get_queryset(self):
        user = self.request.user
        is_ceo = getattr(self.request, 'is_ceo', getattr(user, 'is_ceo', False))
        
        if not is_ceo and (not hasattr(self.request, 'company_id') or not self.request.company_id):
            # Fallback for company_id if not on request (e.g. tests)
            self.request.company_id = getattr(user, 'company_id', None)
            if not self.request.company_id:
                return Case.objects.none()

        if is_ceo:
            queryset = Case.objects.filter(is_deleted=False)
            country = self.request.query_params.get('country')
            if country:
                queryset = queryset.filter(country=country)
        else:
            from apps.permissions.models import UserCompanyPermission
            user_perm = UserCompanyPermission.get_active_for_request(self.request)
            
            # Default filter: company and not deleted
            queryset = Case.objects.filter(
                company_id=self.request.company_id,
                is_deleted=False
            )

            if not user_perm:
                # If no explicit company permission, user might be a freelancer
                # Freelancers: Only see cases where they are the assigned_to
                queryset = queryset.filter(assigned_to=user)
            else:
                role = user_perm.role
                region = getattr(user, 'assigned_region', None)
                
                if role == 'ADMIN':
                    # Admins: Claimed by them OR in ADMIN_POOL (if region matches)
                    # Strict Visibility: ONLY see cases in their assigned_region OR cases they have already claimed.
                    q_claimed = models.Q(assigned_admin=user)
                    q_pool = models.Q(status=Case.Status.ADMIN_POOL)
                    if region:
                        # Only show cases in their assigned region for the pool
                        q_pool &= models.Q(assigned_region=region)
                    
                    queryset = queryset.filter(q_claimed | q_pool)
                    
                elif role in ['MANAGER', 'AGENT']:
                    # Ops: Claimed by them OR in REGIONAL_POOL (if region matches)
                    # Strict Visibility: ONLY see cases in their assigned_region OR cases they have already claimed.
                    q_claimed = models.Q(assigned_ops=user)
                    q_pool = models.Q(status=Case.Status.REGIONAL_POOL)
                    if region:
                        # Only show cases in their assigned region for the pool
                        q_pool &= models.Q(assigned_region=region)
                    
                    queryset = queryset.filter(q_claimed | q_pool)
                else:
                    # Other roles (like VIEWER) or fallback to assigned_to
                    queryset = queryset.filter(assigned_to=user)

        queryset = queryset.select_related(
            'company',
            'verification_type',
            'requesting_organization',
            'assigned_to',
            'team',
            'claimed_by',
            'assigned_admin',
            'assigned_ops',
        )

        search_term = self.request.query_params.get('search')
        if search_term:
            queryset = queryset.filter(search_vector=SearchQuery(search_term))

        return queryset.order_by('-created_at')

    def get_serializer_class(self):
        if self.action == 'create':
            return CaseCreateSerializer
        if self.action == 'assign':
            return CaseAssignSerializer
        if self.action == 'transition':
            return CaseTransitionSerializer
        return CaseSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        case = CaseService.create(serializer.validated_data, request.user.company, actor=request.user)
        out = CaseSerializer(case, context=self.get_serializer_context())
        return Response(out.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def assign(self, request, pk=None):
        case = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        assignee = get_object_or_404(
            User,
            id=serializer.validated_data['assignee_id'],
            company_id=request.company_id,
            is_active=True,
        )
        case = CaseService.assign(case=case, assignee=assignee, actor=request.user)
        return Response(CaseSerializer(case).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='claim')
    def claim_case(self, request, pk=None):
        """
        Claim a case from the pool (Admin Pool or Regional Pool).
        Prevents double-claiming and assigns the user as owner.
        """
        if not hasattr(request, 'company_id') or not request.company_id:
            request.company_id = getattr(request.user, 'company_id', None)
            
        case = self.get_object()
        from apps.permissions.models import UserCompanyPermission
        user_perm = UserCompanyPermission.get_active_for_request(request)
        
        if not user_perm:
            return Response({'error': 'No active permissions found for this company'}, status=status.HTTP_403_FORBIDDEN)

        # Admin Logic: If status is ADMIN_POOL, set assigned_admin=request.user and move to ADMIN_CLAIMED
        if user_perm.role == 'ADMIN':
            if case.status != Case.Status.ADMIN_POOL:
                return Response(
                    {'error': f'Case must be in ADMIN_POOL to be claimed by Admin. Current status: {case.status}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if case.assigned_admin:
                return Response(
                    {'error': f'Case already claimed by Admin: {case.assigned_admin.get_full_name()}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            case.assigned_admin = request.user
            case.status = Case.Status.ADMIN_CLAIMED
            
        # Ops Logic: If status is REGIONAL_POOL, set assigned_ops=request.user and move to OPS_CLAIMED
        elif user_perm.role in ['MANAGER', 'AGENT']:
            if case.status != Case.Status.REGIONAL_POOL:
                return Response(
                    {'error': f'Case must be in REGIONAL_POOL to be claimed by Ops. Current status: {case.status}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if case.assigned_ops:
                return Response(
                    {'error': f'Case already claimed by Ops: {case.assigned_ops.get_full_name()}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            case.assigned_ops = request.user
            case.status = Case.Status.OPS_CLAIMED
            
        else:
            return Response(
                {'error': f'Role {user_perm.role} is not authorized to claim cases'}, 
                status=status.HTTP_403_FORBIDDEN)

        case.save()

        # 2. Audit Logging: Log claim action with User and Country
        AuditService.log(
            company=case.company,
            actor=request.user,
            action='CASE_CLAIMED',
            target_type='Case',
            target_id=case.id,
            metadata={
                'case_id': case.case_id,
                'user_role': user_perm.role,
                'assigned_region': case.assigned_region or case.country,
                'new_status': case.status,
                'message': f'{user_perm.role} {request.user.get_full_name()} claimed Case {case.case_id} for region {case.assigned_region or case.country}'
            }
        )

        return Response(CaseSerializer(case).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='push-to-region')
    def push_to_region(self, request, pk=None):
        """
        Logic for Admins to move a case from ADMIN_CLAIMED to REGIONAL_POOL.
        """
        case = self.get_object()
        from apps.permissions.models import UserCompanyPermission
        user_perm = UserCompanyPermission.get_active_for_request(request)
        
        if not user_perm or user_perm.role != 'ADMIN':
            return Response({'error': 'Only Admins can push to region'}, status=status.HTTP_403_FORBIDDEN)
            
        if case.status != Case.Status.ADMIN_CLAIMED:
            return Response({'error': f'Case must be in ADMIN_CLAIMED status. Current: {case.status}'}, status=status.HTTP_400_BAD_REQUEST)
            
        case.status = Case.Status.REGIONAL_POOL
        case.save()
        
        # Log Audit
        AuditService.log(
            company=case.company,
            actor=request.user,
            action='CASE_PUSHED_TO_REGION',
            target_type='Case',
            target_id=case.id,
            metadata={
                'case_id': case.case_id,
                'country': case.country,
                'message': f'Admin {request.user.get_full_name()} pushed Case {case.case_id} to Regional Pool for {case.country}'
            }
        )
        
        return Response(CaseSerializer(case).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'])
    def transition(self, request, pk=None):
        case = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data['status']

        # Dynamic permission check based on target status
        from apps.permissions.models import UserCompanyPermission
        user_perm = UserCompanyPermission.get_active_for_request(request)
        if not user_perm:
            return Response({'error': 'No permissions found'}, status=status.HTTP_403_FORBIDDEN)

        # Map new workflow permissions
        if new_status in [Case.Status.ADMIN_CLAIMED, Case.Status.OPS_CLAIMED] and not user_perm.has_permission('can_claim_case'):
            return Response({'error': 'Permission denied: can_claim_case required'}, status=status.HTTP_403_FORBIDDEN)
        
        if new_status == Case.Status.REGIONAL_POOL and not user_perm.has_permission('can_assign_case'):
            return Response({'error': 'Permission denied: can_assign_case required'}, status=status.HTTP_403_FORBIDDEN)

        if new_status == Case.Status.COMPLETED and not user_perm.has_permission('can_approve_submission'):
            return Response({'error': 'Permission denied: can_approve_submission required'}, status=status.HTTP_403_FORBIDDEN)
            
        if new_status == Case.Status.SENT and not user_perm.has_permission('can_deliver_case'):
            return Response({'error': 'Permission denied: can_deliver_case required'}, status=status.HTTP_403_FORBIDDEN)

        if new_status == Case.Status.PAID and not user_perm.has_permission('can_mark_paid'):
            return Response({'error': 'Permission denied: can_mark_paid required'}, status=status.HTTP_403_FORBIDDEN)

        # Stage 8: Submission validation for freelancers/agents
        if new_status == Case.Status.PENDING_REVIEW:
            try:
                SubmissionValidator.validate(case)
            except ValueError as exc:
                return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            case = CaseService.transition(
                case=case,
                new_status=new_status,
                actor=request.user,
            )
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(CaseSerializer(case).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """
        Return company-scoped dashboard statistics including SLA metrics.
        """
        user = request.user
        is_ceo = getattr(request, 'is_ceo', getattr(user, 'is_ceo', False))
        company_id = getattr(request, 'company_id', getattr(user, 'company_id', None))
        
        if is_ceo:
            queryset = Case.objects.filter(is_deleted=False)
        else:
            queryset = Case.objects.filter(company_id=company_id, is_deleted=False)

        total_cases = queryset.count()
        overdue_cases = queryset.filter(is_overdue=True).count()
        completed_cases = queryset.filter(status__in=[Case.Status.COMPLETED, Case.Status.SENT, Case.Status.PAID]).count()
        field_exceptions = queryset.filter(status=Case.Status.FIELD_EXCEPTION).count()
        
        # Calculate Total Revenue
        from django.db.models import Sum
        total_revenue = queryset.filter(
            status__in=[Case.Status.COMPLETED, Case.Status.SENT, Case.Status.PAID]
        ).aggregate(Sum('client_revenue'))['client_revenue__sum'] or 0

        # Calculate SLA compliance
        compliance = CaseService.calculate_sla_compliance(company=request.user.company if not is_ceo else None)

        stats = {
            'total_cases': total_cases,
            'overdue_cases': overdue_cases,
            'completed_cases': completed_cases,
            'field_exceptions': field_exceptions,
            'sla_compliance_rate': compliance,
            'active_cases': total_cases - completed_cases,
            'total_revenue': total_revenue,
        }

        return Response(stats, status=status.HTTP_200_OK)

    @action(detail=True, methods=['get'], url_path='review-package')
    def review_package(self, request, pk=None):
        """
        CEO Review assembly view.
        Returns verified docs, freelancer remarks, and approval trail.
        """
        if not hasattr(request, 'company_id') or not request.company_id:
            request.company_id = getattr(request.user, 'company_id', None)
            
        case = self.get_object()
        
        # 1. Verified documents
        verified_docs = case.documents.filter(is_verified=True, is_deleted=False)
        docs_data = [
            {'id': doc.id, 'file_name': doc.file_name, 'type': doc.document_type, 'verified_at': doc.verified_at}
            for doc in verified_docs
        ]
        
        # 2. Freelancer field remarks
        # Assuming findings from the latest submission contain field remarks
        latest_submission = case.submissions.order_by('-submission_date').first()
        field_remarks = latest_submission.findings.get('field_remarks', 'No field remarks recorded.') if latest_submission else 'No submission found.'
        
        # 3. Ops and Admin approval timestamps
        # We can extract these from history or audit logs. For simplicity, let's use historical records.
        approvals = []
        history = case.history.all()
        
        # Look for status transitions to PENDING_REVIEW (Freelancer submitted) and COMPLETED (Admin approved)
        for h in history:
            if h.status == Case.Status.PENDING_REVIEW:
                approvals.append({'role': 'Freelancer', 'submitted_at': h.history_date, 'user': h.history_user.email if h.history_user else None})
                break # Get the most recent one
                
        for h in history:
            if h.status == Case.Status.COMPLETED:
                approvals.append({'role': 'Admin', 'approved_at': h.history_date, 'user': h.history_user.email if h.history_user else None})
                break
        
        # 4. Draft Report
        report_draft = ReportService.generate_client_report_draft(case)
        
        return Response({
            'case_id': case.case_id,
            'subject_name': case.subject_name,
            'verified_documents': docs_data,
            'field_remarks': field_remarks,
            'approval_trail': approvals,
            'report_draft': report_draft
        })

    @action(detail=True, methods=['post'], url_path='dispatch-to-client')
    def dispatch_to_client(self, request, pk=None):
        """
        CEO Final Dispatch.
        Requires is_ceo=True.
        """
        if not hasattr(request, 'company_id') or not request.company_id:
            request.company_id = getattr(request.user, 'company_id', None)
        if not hasattr(request, 'is_ceo'):
            request.is_ceo = getattr(request.user, 'is_ceo', False)

        # Security: Strictly enforce is_ceo=True
        from apps.permissions.models import UserCompanyPermission
        user_perm = UserCompanyPermission.get_active_for_request(request)
        if not user_perm or not user_perm.is_ceo:
            return Response({'error': 'Strictly CEO only: is_ceo=True required'}, status=status.HTTP_403_FORBIDDEN)
            
        case = self.get_object()
        serializer = CaseDispatchSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        client_email = serializer.validated_data['client_email']
        executive_summary = serializer.validated_data['executive_summary']
        
        from apps.cases.services import CasePDFGenerator
        from apps.core.emails import ClientReportEmail
        from django.utils import timezone

        try:
            with transaction.atomic():
                # 1. Generate PDF Report
                pdf_bytes = CasePDFGenerator.generate_pdf(case)
                filename = f"Final_Report_{case.case_id}.pdf"
                
                # 2. Save Final Report to Documents (optional but good practice)
                CasePDFGenerator.save_final_report(case, request.user)
                
                # 3. Send Email Dispatch
                ClientReportEmail.send(
                    case=case,
                    recipient_email=client_email,
                    pdf_bytes=pdf_bytes,
                    filename=filename,
                    executive_summary=executive_summary
                )
                
                # 4. Update Case Status and Timestamps
                # FSM Transitions: COMPLETED -> SENT
                case.mark_sent() # Status to SENT
                case.remarks = executive_summary
                case.dispatched_at = timezone.now()
                case.save()
                
                # Log Audit
                AuditService.log(
                    company=case.company,
                    actor=request.user,
                    action='CEO_DISPATCHED_FINAL_REPORT',
                    target_type='Case',
                    target_id=case.id,
                    metadata={
                        'case_id': case.case_id,
                        'client_email': client_email,
                        'dispatched_at': case.dispatched_at.isoformat(),
                        'message': f'CEO dispatched and completed final report for Case {case.case_id} to {client_email}'
                    }
                )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.exception("Email Dispatch failed")
            return Response({'error': f'Dispatch failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        return Response({
            'message': f'Case {case.case_id} successfully dispatched and completed.',
            'dispatched_at': case.dispatched_at
        })

    @action(detail=True, methods=['get'], url_path='preview-pdf')
    def preview_pdf(self, request, pk=None):
        """
        Generates and returns a preview of the PDF report.
        """
        case = self.get_object()
        from apps.cases.services import CasePDFGenerator
        from django.http import HttpResponse

        try:
            pdf_bytes = CasePDFGenerator.generate_pdf(case)
            response = HttpResponse(pdf_bytes, content_type='application/pdf')
            # Use inline to preview in browser
            response['Content-Disposition'] = f'inline; filename="Preview_{case.case_id}.pdf"'
            return response
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.exception("PDF generation failed")
            return Response({'error': f'PDF generation failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'], url_path='submit-feedback')
    def submit_feedback(self, request, pk=None):
        """
        Submit client feedback for a completed case.
        """
        case = self.get_object()

        # 1. Rule: Only COMPLETED status
        if case.status != Case.Status.COMPLETED:
            return Response(
                {'error': f'Feedback can only be submitted for COMPLETED cases. Current status: {case.status}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. Rule: User must belong to the requesting_organization
        # We assume request.user.company is the RequestingOrganization for this context.
        # This requires checking against case.requesting_organization.
        # In multi-tenant systems, the requesting organization is also a linked company entity.
        if case.requesting_organization.company_ptr != request.user.company:
            return Response(
                {'error': 'Unauthorized: You do not belong to the organization that requested this case.'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = CaseFeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        rating = serializer.validated_data['rating']
        feedback_text = serializer.validated_data.get('feedback', '')

        with transaction.atomic():
            case.client_rating = rating
            case.client_feedback = feedback_text
            case.save(update_fields=['client_rating', 'client_feedback', 'updated_at'])

            # CEO Alert: If rating <= 2
            if rating <= 2:
                print("\n" + "="*50)
                print(f"QUALITY ALERT: Case {case.case_id} received a low rating")
                print(f"Rating: {rating}/5 stars")
                print(f"Feedback: {feedback_text}")
                print(f"Organization: {case.requesting_organization.name}")
                print("="*50 + "\n")

            AuditService.log(
                company=case.company,
                actor=request.user,
                action='CLIENT_FEEDBACK_SUBMITTED',
                target_type='Case',
                target_id=case.id,
                metadata={
                    'rating': rating,
                    'feedback_summary': feedback_text[:100] if feedback_text else '',
                    'case_id': case.case_id
                }
            )

        return Response({
            'message': 'Thank you for your feedback.',
            'case_id': case.case_id,
            'rating': rating
        })
