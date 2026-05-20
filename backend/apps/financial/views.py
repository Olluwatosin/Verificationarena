"""Financial API views."""

import csv
from django.db import transaction as db_transaction
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import AuditService
from apps.cases.models import Case
from apps.core.permissions import IsCEO
from apps.financial.filters import PaymentAuditLogFilter
from apps.financial.models import FinancialSummary, PaymentAuditLog, Transaction
from apps.financial.serializers import (
    BulkApproveSerializer,
    EditPaymentSerializer,
    FinancialSummarySerializer,
    PaymentAuditLogSerializer,
    SetPaymentSerializer,
    TransactionSerializer,
)
from apps.financial.services import FinancialService
from apps.permissions.permissions import (
    CanExportFinancial,
    CanMarkPaid,
    CanSetPayment,
    CanViewFinancial,
)


class PaymentAuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only payment audit log endpoint with financial actions."""

    serializer_class = PaymentAuditLogSerializer
    filterset_class = PaymentAuditLogFilter
    permission_classes = [IsAuthenticated, CanViewFinancial]

    def get_queryset(self):
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return PaymentAuditLog.objects.none()
        return PaymentAuditLog.objects.filter(company_id=self.request.company_id).select_related(
            'company', 'case', 'changed_by'
        ).order_by('-timestamp')

    def get_permissions(self):
        if self.action in ['set_payment', 'edit_payment']:
            return [IsAuthenticated(), CanSetPayment()]
        if self.action == 'mark_paid':
            return [IsAuthenticated(), CanMarkPaid()]
        if self.action == 'export_csv':
            return [IsAuthenticated(), CanExportFinancial()]
        return [permission() for permission in self.permission_classes]

    def _get_company_case(self, case_id):
        return get_object_or_404(
            Case,
            id=case_id,
            company_id=self.request.company_id,
            is_deleted=False,
        )

    @action(detail=False, methods=['post'], url_path='set-payment/(?P<case_id>[^/.]+)')
    def set_payment(self, request, case_id=None):
        serializer = SetPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        case = self._get_company_case(case_id)
        case = FinancialService.set_payment_amount(case, serializer.validated_data['amount'], request.user)
        return Response(
            {
                'case_id': case.case_id,
                'freelancer_payment_amount': case.freelancer_payment_amount,
                'payment_status': case.payment_status,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['post'], url_path='edit-payment/(?P<case_id>[^/.]+)')
    def edit_payment(self, request, case_id=None):
        serializer = EditPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        case = self._get_company_case(case_id)
        case = FinancialService.edit_payment_amount(case, serializer.validated_data['amount'], request.user)
        return Response(
            {
                'case_id': case.case_id,
                'freelancer_payment_amount': case.freelancer_payment_amount,
                'payment_status': case.payment_status,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['post'], url_path='mark-paid/(?P<case_id>[^/.]+)')
    def mark_paid(self, request, case_id=None):
        case = self._get_company_case(case_id)
        try:
            case = FinancialService.mark_as_paid(case, request.user)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {
                'case_id': case.case_id,
                'freelancer_payment_amount': case.freelancer_payment_amount,
                'payment_status': case.payment_status,
                'paid_at': case.paid_at,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['get'], url_path='summary')
    def summary(self, request):
        summary = FinancialService.company_payout_summary(request.company_id)

        now = timezone.now()
        monthly = FinancialSummary.objects.filter(
            company_id=request.company_id,
            year=now.year,
            month=now.month,
        ).first()
        summary['monthly_summary'] = (
            FinancialSummarySerializer(monthly).data if monthly else None
        )
        return Response(summary, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='export')
    def export_csv(self, request):
        """Export company payment records as downloadable CSV."""
        cases = Case.objects.filter(
            company_id=request.company_id,
            is_deleted=False,
            freelancer_payment_amount__isnull=False,
        ).select_related('assigned_to', 'company').order_by('-updated_at')

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="financial_export.csv"'
        writer = csv.writer(response)
        writer.writerow(['case_id', 'freelancer', 'amount', 'status', 'paid_date', 'company'])

        for case in cases:
            freelancer = case.assigned_to.email if case.assigned_to else ''
            writer.writerow([
                case.case_id,
                freelancer,
                case.freelancer_payment_amount,
                case.payment_status,
                case.paid_at.isoformat() if case.paid_at else '',
                case.company.name,
            ])

        return response


class TransactionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for the financial ledger and CEO approval engine.
    """
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        is_ceo = getattr(self.request, 'is_ceo', False)
        if not is_ceo and (not hasattr(self.request, 'company_id') or not self.request.company_id):
            return Transaction.objects.none()

        if is_ceo:
            queryset = Transaction.objects.all()
        else:
            queryset = Transaction.objects.filter(company_id=self.request.company_id)

        return queryset.select_related(
            'case', 'created_by', 'approved_by'
        ).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(
            company_id=self.request.company_id,
            created_by=self.request.user,
            status=Transaction.Status.AWAITING_CEO_APPROVAL
        )

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), CanSetPayment()]
        if self.action in ['approvals_pending', 'bulk_approve']:
            return [IsAuthenticated(), IsCEO()]
        if self.action in ['partial_update', 'update']:
            return [IsAuthenticated()]
        return super().get_permissions()

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        new_status = request.data.get('status')

        if not new_status:
            return super().update(request, *args, **kwargs)

        # CEO logic: Can APPROVE or REJECT
        if new_status in [Transaction.Status.APPROVED, Transaction.Status.REJECTED]:
            if not (request.user.is_ceo or request.user.is_superuser):
                return Response({'detail': 'Only CEOs can approve/reject transactions.'}, status=status.HTTP_403_FORBIDDEN)

            instance.status = new_status
            instance.approved_by = request.user
            instance.save()

            AuditService.log(
                company=instance.company,
                actor=request.user,
                action=f'TRANSACTION_{new_status}',
                target_type='Transaction',
                target_id=instance.id,
                metadata={'amount': str(instance.amount), 'type': instance.transaction_type}
            )
            return Response(TransactionSerializer(instance).data)

        # Finance logic: Can mark as COMPLETED
        if new_status == Transaction.Status.COMPLETED:
            # Check if user has CanMarkPaid permission
            from apps.permissions.models import UserCompanyPermission
            user_perm = UserCompanyPermission.get_active_for_request(request)
            if not (user_perm and user_perm.has_permission('can_mark_paid')) and not request.user.is_superuser:
                return Response({'detail': 'Only Finance can mark transactions as completed.'}, status=status.HTTP_403_FORBIDDEN)

            if instance.status != Transaction.Status.APPROVED:
                return Response({'detail': 'Only approved transactions can be marked as completed.'}, status=status.HTTP_400_BAD_REQUEST)

            instance.status = new_status
            instance.save()

            AuditService.log(
                company=instance.company,
                actor=request.user,
                action='TRANSACTION_COMPLETED',
                target_type='Transaction',
                target_id=instance.id,
                metadata={'amount': str(instance.amount), 'type': instance.transaction_type}
            )
            return Response(TransactionSerializer(instance).data)

        return super().update(request, *args, **kwargs)

    @action(detail=False, methods=['get'], url_path='approvals-pending')
    def approvals_pending(self, request):
        """
        Dashboard endpoint for CEO pending approvals.
        """
        queryset = self.get_queryset().filter(status=Transaction.Status.AWAITING_CEO_APPROVAL)

        # Using separate count and sum for clarity and reliability
        total_count = queryset.count()
        total_payout_sum = queryset.filter(
            transaction_type=Transaction.TransactionType.PAYOUT
        ).aggregate(total=Sum('amount'))['total'] or 0

        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'total_count': total_count,
            'total_payout_sum': total_payout_sum,
            'results': serializer.data
        })

    @action(detail=False, methods=['post'], url_path='bulk-approve')
    def bulk_approve(self, request):
        """
        Bulk approve multiple transactions by CEO.
        """
        serializer = BulkApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        transaction_ids = serializer.validated_data['transaction_ids']

        with db_transaction.atomic():
            transactions = Transaction.objects.filter(
                id__in=transaction_ids,
                company_id=request.company_id,
                status=Transaction.Status.AWAITING_CEO_APPROVAL
            )

            if not transactions.exists():
                return Response({'detail': 'No pending transactions found for provided IDs.'}, status=status.HTTP_404_NOT_FOUND)

            total_sum = transactions.aggregate(total=Sum('amount'))['total'] or 0
            count = transactions.count()

            transactions.update(
                status=Transaction.Status.APPROVED,
                approved_by=request.user
            )

            AuditService.log(
                company_id=request.company_id,
                actor=request.user,
                action='TRANSACTION_BULK_APPROVE',
                target_type='TransactionBulk',
                target_id=request.user.id, # Using user ID as a proxy for the bulk action identifier
                metadata={
                    'count': count,
                    'total_sum': str(total_sum),
                    'transaction_ids': [str(tid) for tid in transaction_ids]
                }
            )

        return Response({
            'message': f'Successfully approved {count} transactions.',
            'total_sum': total_sum
        }, status=status.HTTP_200_OK)
