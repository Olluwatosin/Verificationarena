"""Asynchronous notification delivery tasks."""

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from celery import shared_task

from apps.audit.services import AuditService
from apps.cases.models import Case
from apps.notifications.models import NotificationLog
from apps.permissions.models import UserCompanyPermission
from apps.users.models import User


DEFAULT_TITLES = {
    NotificationLog.NotificationType.CASE_ASSIGNED: 'New case assigned',
    NotificationLog.NotificationType.CASE_STATUS_CHANGED: 'Case status updated',
    NotificationLog.NotificationType.SLA_BREACH: 'SLA breach alert',
    NotificationLog.NotificationType.SLA_WARNING: 'SLA warning',
    NotificationLog.NotificationType.PAYMENT_MARKED_PAID: 'Payment marked as paid',
    NotificationLog.NotificationType.PERMISSION_CHANGED: 'Permissions updated',
    NotificationLog.NotificationType.REPORT_READY: 'Report is ready',
}


def _render_notification_content(notification_type, context):
    """Resolve title/message for a notification payload."""
    title = context.get('title') or DEFAULT_TITLES.get(notification_type, 'Notification')
    message = context.get('message') or context.get('body') or ''
    if not message:
        message = 'You have a new notification in VeriFlow.'
    return title, message


def _send_email(notification_type, recipient, title, message, context):
    """Send HTML + plain-text email using Django email backend abstraction."""
    if not recipient.email:
        return {'email_sent': False, 'reason': 'recipient_has_no_email'}

    template_name = f'notifications/{notification_type}.html'
    template_context = {
        'recipient': recipient,
        'title': title,
        'message': message,
        'context': context,
    }
    html_content = render_to_string(template_name, template_context)
    text_content = strip_tags(html_content)

    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@veriflow.local')
    email = EmailMultiAlternatives(
        subject=title,
        body=text_content,
        from_email=from_email,
        to=[recipient.email],
    )
    email.attach_alternative(html_content, 'text/html')
    email.send(fail_silently=False)
    return {'email_sent': True}


@shared_task(name='apps.notifications.tasks.send_notification')
def send_notification(notification_type, recipient_id, company_id, context=None, send_in_app=True):
    """
    Create in-app notification and send email.
    
    Args:
        notification_type (str): Notification type enum value
        recipient_id (str): Recipient user UUID
        company_id (str): Company UUID scope
        context (dict): Additional render metadata
        send_in_app (bool): Whether to create an in-app NotificationLog
    """
    context = context or {}
    recipient = User.objects.filter(id=recipient_id, company_id=company_id, is_active=True).first()
    if recipient is None:
        return {'status': 'skipped', 'reason': 'recipient_not_found_or_outside_company_scope'}

    title, message = _render_notification_content(notification_type, context)

    metadata = dict(context)
    notification_log = None
    if send_in_app:
        notification_log = NotificationLog.objects.create(
            recipient=recipient,
            company_id=company_id,
            notification_type=notification_type,
            title=title,
            message=message,
            is_read=False,
            metadata=metadata,
        )

    try:
        email_result = _send_email(notification_type, recipient, title, message, context)
        metadata.update(email_result)
    except Exception as exc:
        metadata.update({'email_sent': False, 'email_error': str(exc)})

    if notification_log:
        notification_log.metadata = metadata
        notification_log.save(update_fields=['metadata', 'updated_at'])

    AuditService.log(
        company=recipient.company,
        actor=None,
        action='notification_dispatched',
        target_type='Notification',
        target_id=notification_log.id if notification_log else None,
        metadata={
            'notification_type': notification_type,
            'recipient_id': str(recipient.id),
            'email_sent': metadata.get('email_sent'),
            'in_app_sent': send_in_app,
            'source': 'apps.notifications.tasks.send_notification',
        },
    )

    return {
        'status': 'sent',
        'notification_id': str(notification_log.id) if notification_log else None,
        'recipient_id': str(recipient.id),
    }


@shared_task(name='apps.notifications.tasks.send_sla_breach_notification')
def send_sla_breach_notification(case_ids):
    """
    Notify operations managers and CEOs when cases breach SLA.
    """
    cases = Case.objects.filter(id__in=case_ids).select_related('company', 'assigned_to')
    created = 0

    for case in cases:
        permission_rows = UserCompanyPermission.objects.filter(
            company=case.company,
            role__in=['MANAGER', 'CEO'],
            is_active=True,
        ).select_related('user')

        for perm in permission_rows:
            result = send_notification.delay(
                notification_type=NotificationLog.NotificationType.SLA_BREACH,
                recipient_id=str(perm.user_id),
                company_id=str(case.company_id),
                context={
                    'title': f'SLA breach: {case.case_id}',
                    'message': f'Case {case.case_id} has breached its SLA deadline.',
                    'case_id': case.case_id,
                    'sla_deadline': case.sla_deadline.isoformat() if case.sla_deadline else None,
                },
            )
            if result:
                created += 1

    return {'case_count': len(case_ids), 'notifications_enqueued': created}
