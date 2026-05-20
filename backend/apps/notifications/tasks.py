"""
apps/notifications/tasks.py

Asynchronous notification tasks.
"""

from celery import shared_task
from django.utils import timezone
from datetime import timedelta
from django.db.models import Q

from apps.cases.models import Case
from apps.notifications.models import NotificationLog
from apps.permissions.models import UserCompanyPermission


@shared_task(name='apps.notifications.tasks.send_sla_warning_task')
def send_sla_warning_task():
    """
    Finds cases approaching SLA deadline and notifies relevant users.
    - MEDIUM (Email) when 48 hours remaining.
    - URGENT (Email + Push/In-App) when 24 hours remaining.
    """
    from apps.notifications.services import NotificationService
    
    now = timezone.now()
    urgent_threshold = now + timedelta(hours=24)
    medium_threshold = now + timedelta(hours=48)
    
    # Query cases approaching SLA deadline
    pending_statuses = [
        Case.Status.NEW,
        Case.Status.READY_FOR_ASSIGNMENT,
        Case.Status.ASSIGNED,
        Case.Status.IN_PROGRESS,
        Case.Status.PENDING_OPERATION_APPROVAL,
        Case.Status.PENDING_ADMIN_APPROVAL,
        Case.Status.REOPENED,
    ]
    
    from django.db.models.functions import Coalesce
    from django.db.models import F, ExpressionWrapper, DateTimeField
    
    # Get all potential cases, falling back to 10 days from created_at if sla_deadline is missing
    all_cases = Case.objects.annotate(
        effective_deadline=Coalesce(
            'sla_deadline',
            ExpressionWrapper(F('created_at') + timedelta(days=10), output_field=DateTimeField())
        )
    ).filter(
        effective_deadline__lte=medium_threshold,
        effective_deadline__gt=now,
        status__in=pending_statuses,
        is_deleted=False
    ).select_related('company', 'claimed_by')
    
    notifications_enqueued = 0
    
    for case in all_cases:
        deadline = case.effective_deadline
        is_urgent = deadline <= urgent_threshold
        priority = "URGENT" if is_urgent else "MEDIUM"
        
        # Get potential recipients:
        # 1. The admin who claimed it
        # 2. Managers in that company
        recipients = set()
        if case.claimed_by:
            recipients.add(case.claimed_by)
            
        # Find all Managers in this company
        managers = UserCompanyPermission.objects.filter(
            company=case.company,
            role='MANAGER',
            is_active=True
        ).select_related('user')
        
        for perm in managers:
            recipients.add(perm.user)
            
        for recipient in recipients:
            title = f"{priority} SLA Warning: Case {case.case_id}"
            message = f"Case {case.case_id} for {case.subject_name} is approaching its SLA deadline: {deadline} ({'24' if is_urgent else '48'} hours remaining)."
            
            NotificationService.send(
                notification_type=NotificationLog.NotificationType.SLA_WARNING,
                recipient=recipient,
                context={
                    'title': title,
                    'message': message,
                    'case_id': str(case.id),
                    'case_number': case.case_id,
                    'deadline': deadline.isoformat(),
                    'priority': priority
                },
                send_in_app=is_urgent # Email only for MEDIUM, Email + Push (In-App) for URGENT
            )
            notifications_enqueued += 1
            
    return f"Enqueued {notifications_enqueued} SLA warning notifications for {all_cases.count()} cases."
