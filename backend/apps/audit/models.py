"""
apps/audit/models.py

Audit log models for the Audit app.
Stores immutable business-level security/compliance events.
"""

from django.contrib.postgres.indexes import GinIndex
from django.db import models

from apps.core.models import TimeStampedModel


class AuditLog(TimeStampedModel):
    """
    Immutable business audit entry.

    Responsibilities:
    - Capture security/compliance-relevant actions across modules.
    - Preserve historical records even when related company/user records are deleted.
    - Expose structured metadata for forensic querying.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    actor = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    action = models.CharField(max_length=100, db_index=True)
    target_type = models.CharField(max_length=100, db_index=True)
    target_id = models.UUIDField(db_index=True)
    metadata = models.JSONField(default=dict, blank=True)

    # Indexed for fast audit queries and metadata search.
    class Meta:
        verbose_name_plural = 'Audit Logs'
        indexes = [
            models.Index(fields=['created_at']),
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['company', 'action']),
            models.Index(fields=['target_type', 'target_id']),
            models.Index(fields=['actor', 'created_at']),
            GinIndex(fields=['metadata'], name='auditlog_metadata_gin'),
        ]

    def save(self, *args, **kwargs):
        """
        Persist a new immutable audit row.

        Raises:
            ValueError: If an existing audit row is updated.
        """
        if not self._state.adding and AuditLog.objects.filter(pk=self.pk).exists():
            raise ValueError('AuditLog entries are immutable and cannot be updated.')
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """
        Block deletion of audit entries.

        Raises:
            ValueError: Always, because audit rows are immutable.
        """
        raise ValueError('AuditLog entries are immutable and cannot be deleted.')

    def __str__(self):
        return f'{self.action} on {self.target_type} ({self.target_id})'
