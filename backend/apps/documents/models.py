"""
apps/documents/models.py

Document storage and management for cases.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class Document(TimeStampedModel):
    """
    Documents attached to cases.
    
    Tenant-scoped: Linked to case which is tenant-scoped.
    """
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='documents'
    )
    uploaded_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_documents'
    )
    
    # Document details
    file = models.FileField(upload_to='case_documents/%Y/%m/%d/')
    file_name = models.CharField(max_length=255)
    file_size = models.BigIntegerField(help_text="File size in bytes")
    file_type = models.CharField(max_length=100)
    
    # Document classification
    document_type = models.CharField(
        max_length=50,
        choices=[
            ('ID', 'Identification'),
            ('CERTIFICATE', 'Certificate'),
            ('TRANSCRIPT', 'Transcript'),
            ('REFERENCE', 'Reference Letter'),
            ('EMPLOYMENT', 'Employment Document'),
            ('OTHER', 'Other'),
        ]
    )
    
    # Metadata
    description = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_documents'
    )
    
    # Soft delete
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    # Indexed for fast case document queries
    class Meta:
        verbose_name_plural = 'Documents'
        indexes = [
            models.Index(fields=['case', 'created_at']),
            models.Index(fields=['case', 'document_type']),
            models.Index(fields=['uploaded_by']),
            models.Index(fields=['is_deleted']),
        ]
    
    def __str__(self):
        return f"{self.file_name} - {self.case.case_id}"
