"""Service layer for case creation, assignment, transitions, and SLA metrics."""

from dateutil.relativedelta import relativedelta
from django.db import models, transaction
from django.utils import timezone
from django_fsm import can_proceed

from apps.audit.services import AuditService
from apps.cases.models import Case
from apps.notifications.models import NotificationLog
from apps.notifications.services import NotificationService


class CaseService:
    """Encapsulates business logic for case lifecycle operations."""

    TRANSITION_METHODS = {
        Case.Status.READY_FOR_ASSIGNMENT: 'mark_ready',
        Case.Status.ASSIGNED: 'mark_assigned',
        Case.Status.PENDING_OPERATION_APPROVAL: 'submit_for_operation_review',
        Case.Status.PENDING_ADMIN_APPROVAL: 'approve_by_operation',
        Case.Status.COMPLETED: 'approve_by_admin',
        Case.Status.SENT: 'mark_sent',
        Case.Status.PAID: 'mark_paid',
        Case.Status.REOPENED: 'reopen',
    }

    @staticmethod
    @transaction.atomic
    def create(data, company, actor=None):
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
    def assign(case, assignee, actor):
        """
        Assign a case to a user and move status to ASSIGNED when valid.
        """
        old_status = case.status
        case.assigned_to = assignee

        if case.status == Case.Status.READY_FOR_ASSIGNMENT:
            transition_method = getattr(case, 'mark_assigned')
            if not can_proceed(transition_method):
                raise ValueError(f'Cannot assign case from state {case.status}')
            transition_method()
        elif case.status != Case.Status.ASSIGNED:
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
        if new_status == Case.Status.IN_PROGRESS:
            if case.status == Case.Status.PENDING_OPERATION_APPROVAL:
                return 'return_to_freelancer'
            return 'start_processing'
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
