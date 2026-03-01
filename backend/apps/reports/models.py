"""
apps/reports/models.py

Report domain models for asynchronous case report generation.
"""

from django.db import models

from apps.core.models import TimeStampedModel


class ReportRequest(TimeStampedModel):
    """
    Tracks lifecycle of a generated report for a company-scoped case.

    Responsibilities:
    - Stores generation status and request actor
    - Links generated output to Document record
    - Provides retrieval state for download endpoint
    """

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PROCESSING = 'PROCESSING', 'Processing'
        COMPLETED = 'COMPLETED', 'Completed'
        FAILED = 'FAILED', 'Failed'

    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='report_requests',
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='report_requests',
    )
    requested_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='requested_reports',
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    output_document = models.ForeignKey(
        'documents.Document',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_reports',
    )
    generated_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)

    # Indexed for fast company/case report retrieval checks.
    class Meta:
        verbose_name_plural = 'Report Requests'
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['company', 'status']),
            models.Index(fields=['case', 'created_at']),
            models.Index(fields=['case', 'status']),
        ]

    def __str__(self):
        return f'{self.case.case_id} - {self.status}'
