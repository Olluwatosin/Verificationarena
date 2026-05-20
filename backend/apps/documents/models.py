"""
apps/documents/models.py

Document storage models for the Documents app.
Handles company-scoped case attachments with secure retrieval metadata.
"""

from django.db import models
from simple_history.models import HistoricalRecords

from apps.core.models import TimeStampedModel


class Document(TimeStampedModel):
    """
    Company-scoped document attached to a verification case.

    Responsibilities:
    - Stores uploaded evidence/report files
    - Persists normalized file metadata used for validation and downloads
    - Enforces tenant isolation via company foreign key
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='documents',
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='documents',
    )
    uploaded_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_documents',
    )

    # Document details.
    file = models.FileField(upload_to='documents/%Y/%m/%d/')
    file_name = models.CharField(max_length=255)
    file_size = models.BigIntegerField(help_text='File size in bytes')
    file_type = models.CharField(max_length=100)

    # Document classification for frontend filtering and workflow handling.
    class DocumentType(models.TextChoices):
        SITE_PHOTO = 'SITE_PHOTO', 'Site Photo'
        SIGNED_CERTIFICATE = 'SIGNED_CERTIFICATE', 'Signed Certificate'
        IDENTITY_ID = 'IDENTITY_ID', 'Identity ID'
        SUPPORTING_DOC = 'SUPPORTING_DOC', 'Supporting Document'
        FINAL_REPORT = 'FINAL_REPORT', 'Final Verification Report'

    document_type = models.CharField(
        max_length=50,
        choices=DocumentType.choices,
        default=DocumentType.SUPPORTING_DOC
    )

    # Metadata
    description = models.TextField(blank=True)
    metadata = models.JSONField(
        default=dict, 
        blank=True, 
        help_text='Stores GPS Lat/Long, Device Info, and Original File Size'
    )
    
    is_verified = models.BooleanField(default=False)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_documents',
    )

    # Soft delete
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    history = HistoricalRecords()

    # Indexed for fast company-scoped and case-scoped document retrieval.
    class Meta:
        verbose_name_plural = 'Documents'
        indexes = [
            models.Index(fields=['company']),
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['company', 'document_type']),
            models.Index(fields=['case', 'created_at']),
            models.Index(fields=['case', 'document_type']),
            models.Index(fields=['uploaded_by']),
            models.Index(fields=['is_deleted']),
        ]

    def __str__(self):
        return f"{self.file_name} - {self.case.case_id}"
