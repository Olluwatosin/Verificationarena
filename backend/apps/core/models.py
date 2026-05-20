"""
apps/core/models.py

Base models for VeriFlow.
All models inherit from TimeStampedModel for consistent created_at/updated_at tracking.
"""

import uuid
from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base model providing UUID primary key and timestamp fields.
    
    All VeriFlow models should inherit from this to ensure:
    - UUID-based primary keys for security and scalability
    - Automatic created_at and updated_at tracking
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        ordering = ['-created_at']


class WebhookConfig(TimeStampedModel):
    """
    Client webhook configuration.
    
    Tenant-scoped: Each company can have multiple webhook endpoints.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='webhook_configs'
    )
    url = models.URLField(max_length=500)
    secret_key = models.CharField(max_length=255, blank=True, help_text='Used for HMAC signatures')
    is_active = models.BooleanField(default=True)
    
    # Event subscriptions (simple list for now)
    events = models.JSONField(default=list, help_text='List of subscribed events, e.g., ["case.completed"]')
    
    class Meta:
        verbose_name_plural = 'Webhook Configurations'
        indexes = [
            models.Index(fields=['company', 'is_active']),
        ]

    def __str__(self):
        return f"Webhook for {self.company.name}: {self.url}"


class WebhookLog(TimeStampedModel):
    """
    Tracks outgoing webhook requests and their status.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='webhook_logs'
    )
    webhook_config = models.ForeignKey(
        WebhookConfig,
        on_delete=models.SET_NULL,
        null=True,
        related_name='delivery_logs'
    )
    event_type = models.CharField(max_length=100)
    payload = models.JSONField()
    
    # Delivery status
    status_code = models.IntegerField(null=True, blank=True)
    response_body = models.TextField(blank=True)
    is_success = models.BooleanField(default=False)
    attempt_count = models.IntegerField(default=1)

    class Meta:
        verbose_name_plural = 'Webhook Logs'
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['is_success', 'created_at']),
        ]

    def __str__(self):
        return f"Webhook {self.event_type} to {self.company.name} (Success: {self.is_success})"
