"""apps/notifications/tasks/delivery.py

Asynchronous notification delivery tasks.
"""

from celery import shared_task
from django.utils import timezone

from apps.cases.models import Case
from apps.notifications.models import NotificationLog


@shared_task(name='apps.notifications.tasks.send_sla_breach_notification')
def send_sla_breach_notification(case_ids):
    """
    Create SLA breach notifications for overdue cases.

    Args:
        case_ids (list[str]): Case UUID values.

    Returns:
        dict: Notification creation counters.
    """
    cases = Case.objects.filter(id__in=case_ids).select_related('company', 'assigned_to')

    created = 0
    for case in cases:
        recipient = case.assigned_to
        NotificationLog.objects.create(
            company=case.company,
            recipient=recipient,
            notification_type='IN_APP',
            subject=f'SLA breach for case {case.case_id}',
            message=(
                f'Case {case.case_id} has breached SLA deadline '
                f'({case.sla_deadline.isoformat() if case.sla_deadline else "N/A"}).'
            ),
            recipient_email=recipient.email if recipient else '',
            status='SENT',
            sent_at=timezone.now(),
            related_case=case,
            metadata={'event': 'SLA_BREACH'},
        )
        created += 1

    return {
        'case_count': len(case_ids),
        'notifications_created': created,
    }
