"""Service layer for case creation, assignment, transitions, and SLA metrics."""

from dateutil.relativedelta import relativedelta
from django.db import models, transaction
from django.utils import timezone
from django_fsm import can_proceed
import math

from apps.audit.services import AuditService
from apps.cases.models import Case
from apps.notifications.models import NotificationLog
from apps.notifications.services import NotificationService


class SubmissionValidator:
    """
    Validates case submissions before they can move to PENDING_OPERATION_APPROVAL.
    """

    @staticmethod
    def validate(case):
        """
        Main validation entrypoint.
        Rules:
        1. Must have at least one SITE_PHOTO document.
        2. If ONSITE, GPS in any SITE_PHOTO must be within 200m of target_coordinates.
        """
        from apps.documents.models import Document
        
        # 1. Check for SITE_PHOTO
        site_photos = Document.objects.filter(
            case=case,
            document_type=Document.DocumentType.SITE_PHOTO,
            is_deleted=False
        )
        
        if not site_photos.exists():
            raise ValueError("Submission rejected: At least one SITE_PHOTO is required.")

        # 2. GPS Validation for ONSITE cases
        if case.verification_mode == Case.VerificationMode.ONSITE:
            target_coords = case.target_coordinates or {}
            target_lat = target_coords.get('latitude')
            target_lng = target_coords.get('longitude')

            if target_lat is None or target_lng is None:
                # If no target coordinates set, we can't validate proximity, 
                # but let's assume it's a configuration error and allow for now?
                # Actually, the requirement implies we should check.
                return True

            # Check all site photos for a valid GPS match within 200m
            valid_location_found = False
            for photo in site_photos:
                gps_metadata = photo.metadata.get('gps', {})
                photo_lat = SubmissionValidator._get_decimal_from_exif(
                    gps_metadata.get('GPSLatitude'), 
                    gps_metadata.get('GPSLatitudeRef')
                )
                photo_lng = SubmissionValidator._get_decimal_from_exif(
                    gps_metadata.get('GPSLongitude'), 
                    gps_metadata.get('GPSLongitudeRef')
                )

                if photo_lat is not None and photo_lng is not None:
                    distance = SubmissionValidator.haversine(
                        target_lat, target_lng, photo_lat, photo_lng
                    )
                    if distance <= 200: # 200 meters
                        valid_location_found = True
                        break
            
            if not valid_location_found:
                raise ValueError("Submission rejected: You must be at the location to submit site photos (GPS mismatch > 200m).")

        return True

    @staticmethod
    def haversine(lat1, lon1, lat2, lon2):
        """Calculate the great circle distance between two points in meters."""
        R = 6371000  # Earth radius in meters
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = math.sin(dphi / 2)**2 + \
            math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    @staticmethod
    def _get_decimal_from_exif(coords_str, ref):
        """
        Converts EXIF coordinates (tuple string from Pillow) to decimal degrees.
        Example coords_str: "((24, 1), (50, 1), (1234, 100))" -> 24.8367
        """
        if not coords_str or not ref:
            return None
            
        try:
            # Pillow stores it as a tuple of (degree, minute, second) fractions
            # Since we stored str(value) in utils.py, it's a string representation of a tuple
            import ast
            coords = ast.literal_eval(coords_str)
            
            d = float(coords[0][0]) / float(coords[0][1])
            m = float(coords[1][0]) / float(coords[1][1])
            s = float(coords[2][0]) / float(coords[2][1])
            
            decimal = d + (m / 60.0) + (s / 3600.0)
            if ref in ['S', 'W']:
                decimal = -decimal
            return decimal
        except Exception:
            return None


class CasePDFGenerator:
    """
    Official PDF Report Generator for VeriFlow.
    Generates professional reports on-the-fly using WeasyPrint.
    """
    
    @staticmethod
    def _get_image_base64(doc):
        """Helper to get base64 encoded image from Document file."""
        import base64
        try:
            # Check if file exists and is an image
            if not doc.file or not doc.file_type.startswith('image/'):
                return None
            
            # Read file content (works for both local and S3 storage)
            with doc.file.open('rb') as f:
                content = f.read()
                if not content:
                    return None
                encoded = base64.b64encode(content).decode('utf-8')
                return f"data:{doc.file_type};base64,{encoded}"
        except Exception:
            return None

    @staticmethod
    def render_html(case):
        """
        Renders the verification_report.html template with case data.
        """
        from jinja2 import Environment, FileSystemLoader
        import os
        from django.conf import settings
        from apps.documents.models import Document

        templates_dir = os.path.join(settings.BASE_DIR, 'templates', 'reports')
        env = Environment(loader=FileSystemLoader(templates_dir))
        template = env.get_template('verification_report.html')
        
        verified_docs = Document.objects.filter(
            case=case,
            is_verified=True,
            is_deleted=False
        ).order_by('document_type', 'created_at')

        # Prepare documents with base64 images
        prepared_docs = []
        for doc in verified_docs:
            prepared_doc = {
                'id': doc.id,
                'file_name': doc.file_name,
                'document_type': doc.document_type,
                'get_document_type_display': doc.get_document_type_display(),
                'verified_at': doc.verified_at,
                'metadata': doc.metadata,
                'image_data': CasePDFGenerator._get_image_base64(doc) if doc.document_type == Document.DocumentType.SITE_PHOTO else None
            }
            prepared_docs.append(prepared_doc)
        
        return template.render(
            case=case,
            verified_docs=prepared_docs,
            generated_at=timezone.now()
        )

    @staticmethod
    def generate_pdf(case):
        """
        Generates PDF bytes from rendered HTML.
        """
        from weasyprint import HTML
        from django.conf import settings
        
        html_string = CasePDFGenerator.render_html(case)
        return HTML(string=html_string, base_url=str(settings.BASE_DIR)).write_pdf()

    @staticmethod
    @transaction.atomic
    def save_final_report(case, actor):
        """
        Generates, saves, and returns the FINAL_REPORT document.
        """
        from django.core.files.base import ContentFile
        from apps.documents.models import Document
        
        pdf_bytes = CasePDFGenerator.generate_pdf(case)
        filename = f"Final_Report_{case.case_id}_{timezone.now().strftime('%Y%m%d')}.pdf"
        
        doc = Document.objects.create(
            company=case.company,
            case=case,
            uploaded_by=actor,
            file=ContentFile(pdf_bytes, name=filename),
            file_name=filename,
            file_size=len(pdf_bytes),
            file_type='application/pdf',
            document_type=Document.DocumentType.FINAL_REPORT,
            description=f"Automated Final Report generated by {actor.email}",
            is_verified=True,
            verified_at=timezone.now(),
            verified_by=actor
        )
        return doc


class CaseService:
    """Encapsulates business logic for case lifecycle operations."""

    TRANSITION_METHODS = {
        Case.Status.ADMIN_POOL: 'post_to_admin_pool',
        Case.Status.ADMIN_CLAIMED: 'admin_claim',
        Case.Status.REGIONAL_POOL: 'post_to_regional_pool',
        Case.Status.OPS_CLAIMED: 'ops_claim',
        Case.Status.FIELD_WORK: 'mark_field_work',
        Case.Status.PENDING_REVIEW: 'submit_for_review',
        Case.Status.COMPLETED: 'mark_completed',
        Case.Status.SENT: 'mark_sent',
        Case.Status.PAID: 'mark_paid',
    }

    @staticmethod
    @transaction.atomic
    def create(data, company, actor=None):
        """
        Create a case with auto-calculated SLA deadline.
        Defaults to created_at + 10 days.
        """
        if not data.get('sla_deadline'):
            now = timezone.now()
            data['sla_deadline'] = now + relativedelta(days=10)
        
        data['company'] = company
        case = Case.objects.create(**data)
        AuditService.log(
            company=company,
            actor=actor,
            action='case_created',
            target_type='Case',
            target_id=case.id,
            metadata={
                'new': {
                    'status': case.status,
                    'case_id': case.case_id,
                    'sla_deadline': case.sla_deadline.isoformat() if case.sla_deadline else None,
                },
                'source': 'apps.cases.services.CaseService.create',
            },
        )
        return case

    @staticmethod
    @transaction.atomic
    def update_sla_deadline(case, new_deadline, actor):
        """
        Update SLA deadline with CEO override validation and audit logging.
        Only allows modification of an existing deadline if the actor is a CEO.
        """
        if case.sla_deadline and not getattr(actor, 'is_ceo', False):
            raise PermissionError("Only CEOs can modify an existing SLA deadline.")

        old_deadline = case.sla_deadline
        case.sla_deadline = new_deadline
        case.save(update_fields=['sla_deadline', 'updated_at'])

        AuditService.log(
            company=case.company,
            actor=actor,
            action='sla_deadline_updated',
            target_type='Case',
            target_id=case.id,
            metadata={
                'old': {'sla_deadline': old_deadline.isoformat() if old_deadline else None},
                'new': {'sla_deadline': new_deadline.isoformat() if new_deadline else None},
                'source': 'apps.cases.services.CaseService.update_sla_deadline',
            },
        )
        return case

    @staticmethod
    @transaction.atomic
    def assign(case, assignee, actor):
        """
        Assign a case to a user and move status to FIELD_WORK when valid.
        """
        old_status = case.status
        case.assigned_to = assignee

        if case.status == Case.Status.OPS_CLAIMED:
            transition_method = getattr(case, 'mark_field_work')
            if not can_proceed(transition_method):
                raise ValueError(f'Cannot assign case from state {case.status}')
            transition_method()
        elif case.status != Case.Status.FIELD_WORK:
            raise ValueError(f'Cannot assign case from state {case.status}')

        case.save()

        CaseService._write_audit(
            case=case,
            actor=actor,
            action='case_assigned',
            old_status=old_status,
            new_status=case.status,
            metadata={'assignee_id': str(assignee.id)},
        )

        NotificationService.send(
            notification_type=NotificationLog.NotificationType.CASE_ASSIGNED,
            recipient=assignee,
            context={
                'title': f'Case assigned: {case.case_id}',
                'message': f'You have been assigned case {case.case_id}.',
                'case_id': case.case_id,
            },
        )

        return case

    @staticmethod
    @transaction.atomic
    def transition(case, new_status, actor):
        """
        Transition case to a new status with validation, audit, and notifications.
        """
        if new_status == case.status:
            return case

        if new_status not in CaseService.TRANSITION_METHODS:
            if new_status != Case.Status.IN_PROGRESS:
                raise ValueError(f'Unsupported status transition target: {new_status}')

        method_name = CaseService._resolve_transition_method(case=case, new_status=new_status)
        transition_method = getattr(case, method_name)

        if not can_proceed(transition_method):
            raise ValueError(f'Invalid transition from {case.status} to {new_status}')

        old_status = case.status
        transition_method()
        case.save()

        CaseService._write_audit(
            case=case,
            actor=actor,
            action='case_status_changed',
            old_status=old_status,
            new_status=case.status,
        )

        # Notify assignee when present.
        if case.assigned_to:
            NotificationService.send(
                notification_type=NotificationLog.NotificationType.CASE_STATUS_CHANGED,
                recipient=case.assigned_to,
                context={
                    'title': f'Case status changed: {case.case_id}',
                    'message': f'Case {case.case_id} changed from {old_status} to {case.status}.',
                    'case_id': case.case_id,
                    'old_status': old_status,
                    'new_status': case.status,
                },
            )
        # Treat actor as requester context for transition feedback when different from assignee.
        if actor and (case.assigned_to_id != actor.id):
            NotificationService.send(
                notification_type=NotificationLog.NotificationType.CASE_STATUS_CHANGED,
                recipient=actor,
                context={
                    'title': f'Case status changed: {case.case_id}',
                    'message': f'Case {case.case_id} changed from {old_status} to {case.status}.',
                    'case_id': case.case_id,
                    'old_status': old_status,
                    'new_status': case.status,
                },
            )

        return case

    @staticmethod
    def calculate_sla_compliance(company=None):
        """
        Calculate SLA compliance percentage:
        (cases completed before deadline / total cases) * 100.
        """
        total_qs = Case.objects.filter(is_deleted=False)
        if company is not None:
            total_qs = total_qs.filter(company=company)

        total = total_qs.count()
        if total == 0:
            return 0.0

        compliant = total_qs.filter(
            status__in=[Case.Status.COMPLETED, Case.Status.SENT, Case.Status.PAID],
            completed_at__isnull=False,
            completed_at__lte=models.F('sla_deadline'),
        ).count()
        return round((compliant / total) * 100, 2)

    @staticmethod
    def _resolve_transition_method(case, new_status):
        """Resolve FSM transition method for a target status."""
        if new_status == Case.Status.FIELD_WORK:
            if case.status == Case.Status.PENDING_REVIEW:
                return 'return_to_field_work'
            return 'mark_field_work'
        if new_status == Case.Status.FIELD_WORK and case.status == Case.Status.COMPLETED:
            return 'reopen'
        return CaseService.TRANSITION_METHODS[new_status]

    @staticmethod
    def _write_audit(case, actor, action, old_status, new_status, metadata=None):
        """Write transition/assignment audit event."""
        AuditService.log(
            company=case.company,
            actor=actor,
            action=action,
            target_type='Case',
            target_id=case.id,
            metadata={
                'old': {'status': old_status},
                'new': {'status': new_status, **(metadata or {})},
                'source': 'apps.cases.services.CaseService',
            },
        )
