"""apps/cases/tasks/sla.py

SLA-related asynchronous tasks for case management.
"""

from celery import shared_task
from django.utils import timezone

from apps.cases.models import Case
from apps.notifications.tasks import send_sla_breach_notification


@shared_task(name='apps.cases.tasks.check_sla_deadlines')
def check_sla_deadlines():
    """
    Mark overdue cases and enqueue SLA-breach notifications.

    Returns:
        dict: Counters for processed overdue cases.
    """
    now = timezone.now()
    overdue_qs = Case.objects.filter(
        sla_deadline__lt=now,
        is_overdue=False,
    ).exclude(status__in=[Case.Status.COMPLETED, Case.Status.PAID])

    case_ids = list(overdue_qs.values_list('id', flat=True))
    updated_count = overdue_qs.update(is_overdue=True)

    if case_ids:
        send_sla_breach_notification.delay([str(case_id) for case_id in case_ids])

    return {
        'checked_at': now.isoformat(),
        'overdue_count': updated_count,
    }
