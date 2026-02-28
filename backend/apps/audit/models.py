"""
apps/audit/models.py

Audit logging for all system activities.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    """
    Comprehensive audit trail for all system activities.
    
    Tenant-scoped: Tracks activities within a company context.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='audit_logs'
    )
    user = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_logs'
    )
    
    # Action details
    action = models.CharField(
        max_length=50,
        choices=[
            ('CREATE', 'Create'),
            ('UPDATE', 'Update'),
            ('DELETE', 'Delete'),
            ('VIEW', 'View'),
            ('EXPORT', 'Export'),
            ('LOGIN', 'Login'),
            ('LOGOUT', 'Logout'),
            ('STATUS_CHANGE', 'Status Change'),
            ('ASSIGNMENT', 'Assignment'),
            ('UPLOAD', 'Upload'),
            ('DOWNLOAD', 'Download'),
        ],
        db_index=True
    )
    
    # Entity details
    entity_type = models.CharField(
        max_length=50,
        help_text="Model name (e.g., Case, Document, User)"
    )
    entity_id = models.CharField(
        max_length=100,
        help_text="ID of the affected entity"
    )
    
    # Change tracking
    old_value = models.JSONField(null=True, blank=True)
    new_value = models.JSONField(null=True, blank=True)
    
    # Context
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Indexed for fast audit queries
    class Meta:
        verbose_name_plural = 'Audit Logs'
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['company', 'action']),
            models.Index(fields=['company', 'entity_type']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['entity_type', 'entity_id']),
        ]
    
    def __str__(self):
        return f"{self.action} on {self.entity_type} by {self.user}"
