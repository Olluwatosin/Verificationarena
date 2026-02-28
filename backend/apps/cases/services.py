"""Service layer for case creation, assignment, transitions, and SLA metrics."""

from dateutil.relativedelta import relativedelta
from django.db import models, transaction
from django.utils import timezone
from django_fsm import can_proceed

from apps.audit.models import AuditLog
from apps.cases.models import Case
from apps.notifications.models import NotificationLog
from apps.notifications.services import NotificationService


class CaseService:
    """Encapsulates business logic for case lifecycle operations."""

    TRANSITION_METHODS = {
        Case.Status.ASSIGNED: 'mark_assigned',
        Case.Status.IN_PROGRESS: 'start_processing',
        Case.Status.SUBMITTED: 'submit',
        Case.Status.APPROVED: 'approve',
        Case.Status.COMPLETED: 'complete',
        Case.Status.PAID: 'mark_paid',
        Case.Status.REOPENED: 'reopen',
    }

    @staticmethod
    @transaction.atomic
    def create(data, company):
        """
        Create a case with auto-calculated SLA deadline from verification_type.sla_days.
        """
        verification_type = data['verification_type']
        now = timezone.now()
        sla_days = getattr(verification_type, 'sla_days', None)
        if sla_days is None:
            sla_days = max(1, int((verification_type.default_sla_hours or 24) / 24))
        data['sla_deadline'] = now + relativedelta(days=sla_days)
        data['company'] = company
        return Case.objects.create(**data)

    @staticmethod
    @transaction.atomic
    def assign(case, assignee, actor):
        """
        Assign a case to a user and move status to ASSIGNED when valid.
        """
        old_status = case.status
        case.assigned_to = assignee
        if case.status == Case.Status.NEW:
            transition_method = getattr(case, 'mark_assigned')
            if not can_proceed(transition_method):
                raise ValueError(f'Cannot assign case from state {case.status}')
            transition_method()
        case.save()

        CaseService._write_audit(
            case=case,
            actor=actor,
            action='ASSIGNMENT',
            old_status=old_status,
            new_status=case.status,
            description=f'Case assigned to {assignee.email}',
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
            raise ValueError(f'Unsupported status transition target: {new_status}')

        method_name = CaseService.TRANSITION_METHODS[new_status]
        transition_method = getattr(case, method_name)

        if not can_proceed(transition_method):
            raise ValueError(f'Invalid transition from {case.status} to {new_status}')

        old_status = case.status
        transition_method()
        case.save()

        CaseService._write_audit(
            case=case,
            actor=actor,
            action='STATUS_CHANGE',
            old_status=old_status,
            new_status=case.status,
            description=f'Status changed from {old_status} to {case.status}',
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
            status__in=[Case.Status.COMPLETED, Case.Status.PAID],
            completed_at__isnull=False,
            completed_at__lte=models.F('sla_deadline'),
        ).count()
        return round((compliant / total) * 100, 2)

    @staticmethod
    def _write_audit(case, actor, action, old_status, new_status, description, metadata=None):
        """Write transition/assignment audit event."""
        AuditLog.objects.create(
            company=case.company,
            user=actor,
            action=action,
            entity_type='Case',
            entity_id=str(case.id),
            old_value={'status': old_status},
            new_value={'status': new_status, **(metadata or {})},
            description=description,
        )
