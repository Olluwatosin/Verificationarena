"""
apps/notifications/models.py

Notification tracking and in-app delivery logs.
"""

from django.db import models
from simple_history.models import HistoricalRecords
from apps.core.models import TimeStampedModel


class BaseNotification(TimeStampedModel):
    """
    Abstract base model for notifications with restricted delivery channels.
    """
    class Channel(models.TextChoices):
        EMAIL = 'EMAIL', 'Email'
        PUSH = 'PUSH', 'Push'

    channel = models.CharField(
        max_length=10,
        choices=Channel.choices,
        default=Channel.EMAIL,
        db_index=True
    )

    class Meta:
        abstract = True


class NotificationLog(BaseNotification):
    """
    In-app notification record for a company-scoped recipient.
    """

    class NotificationType(models.TextChoices):
        CASE_ASSIGNED = 'case_assigned', 'Case Assigned'
        CASE_STATUS_CHANGED = 'case_status_changed', 'Case Status Changed'
        SLA_BREACH = 'sla_breach', 'SLA Breach'
        SLA_WARNING = 'sla_warning', 'SLA Warning'
        PAYMENT_MARKED_PAID = 'payment_marked_paid', 'Payment Marked Paid'
        PERMISSION_CHANGED = 'permission_changed', 'Permission Changed'
        REPORT_READY = 'report_ready', 'Report Ready'

    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='notification_logs'
    )
    recipient = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='received_notifications'
    )

    notification_type = models.CharField(
        max_length=50,
        choices=NotificationType.choices,
        db_index=True,
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name_plural = 'Notification Logs'
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['recipient', 'created_at']),
            models.Index(fields=['recipient', 'is_read', 'created_at']),
            models.Index(fields=['notification_type', 'created_at']),
        ]

    def __str__(self):
        recipient = self.recipient.email if self.recipient else 'unknown'
        return f"{self.notification_type} to {recipient}"
