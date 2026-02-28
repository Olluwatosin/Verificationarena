"""
apps/notifications/models.py

Notification tracking and logging.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class NotificationLog(TimeStampedModel):
    """
    Tracks all notifications sent by the system.
    
    Tenant-scoped: Notifications are company-specific.
    """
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
    
    # Notification details
    notification_type = models.CharField(
        max_length=50,
        choices=[
            ('EMAIL', 'Email'),
            ('SMS', 'SMS'),
            ('IN_APP', 'In-App'),
            ('PUSH', 'Push Notification'),
        ]
    )
    
    # Content
    subject = models.CharField(max_length=255)
    message = models.TextField()
    
    # Delivery details
    recipient_email = models.EmailField(blank=True)
    recipient_phone = models.CharField(max_length=20, blank=True)
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('PENDING', 'Pending'),
            ('SENT', 'Sent'),
            ('DELIVERED', 'Delivered'),
            ('FAILED', 'Failed'),
            ('BOUNCED', 'Bounced'),
        ],
        default='PENDING'
    )
    
    # Timestamps
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    # Related entity
    related_case = models.ForeignKey(
        'cases.Case',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )
    
    # Error tracking
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    # Indexed for fast notification queries
    class Meta:
        verbose_name_plural = 'Notification Logs'
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['company', 'status']),
            models.Index(fields=['recipient', 'created_at']),
            models.Index(fields=['notification_type', 'status']),
            models.Index(fields=['related_case']),
        ]
    
    def __str__(self):
        return f"{self.notification_type} to {self.recipient_email} - {self.status}"
