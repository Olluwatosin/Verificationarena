"""
apps/cases/models.py

Case management models with FSM for status transitions.
"""

from django.db import models
from django_fsm import FSMField, transition
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector, SearchVectorField
from simple_history.models import HistoricalRecords
from apps.core.models import TimeStampedModel


class Case(TimeStampedModel):
    """
    Main case entity for verification requests.
    
    Tenant-scoped: Each case belongs to a company.
    Uses FSM for status management.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='cases'
    )
    case_id = models.CharField(max_length=50, unique=True, db_index=True)
    
    # Requesting organization details
    requesting_organization = models.ForeignKey(
        'companies.RequestingOrganization',
        on_delete=models.PROTECT,
        related_name='cases'
    )
    
    # Verification details
    verification_type = models.ForeignKey(
        'verification.VerificationType',
        on_delete=models.PROTECT,
        related_name='cases'
    )
    
    # Subject information
    subject_name = models.CharField(max_length=255)
    subject_email = models.EmailField(blank=True)
    subject_phone = models.CharField(max_length=20, blank=True)
    subject_country = models.CharField(max_length=100, blank=True)
    subject_state = models.CharField(max_length=100, blank=True)
    
    # Verification mode
    class VerificationMode(models.TextChoices):
        ONLINE = 'ONLINE', 'Online'
        ONSITE = 'ONSITE', 'Onsite (Physical)'
    
    verification_mode = models.CharField(
        max_length=20,
        choices=VerificationMode.choices,
        default=VerificationMode.ONLINE
    )
    
    class Status(models.TextChoices):
        NEW = 'NEW', 'New'
        ASSIGNED = 'ASSIGNED', 'Assigned'
        IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
        SUBMITTED = 'SUBMITTED', 'Submitted'
        APPROVED = 'APPROVED', 'Approved'
        COMPLETED = 'COMPLETED', 'Completed'
        PAID = 'PAID', 'Paid'
        REOPENED = 'REOPENED', 'Reopened'

    # Case status using FSM
    status = FSMField(
        default=Status.NEW,
        choices=Status.choices,
        protected=True
    )
    
    # Assignment
    assigned_to = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_cases'
    )
    
    # SLA tracking
    sla_deadline = models.DateTimeField(null=True, blank=True, db_index=True)
    is_overdue = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Financial tracking
    payment_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    payment_status = models.CharField(
        max_length=20,
        choices=[
            ('UNSET', 'Unset'),
            ('PENDING', 'Pending'),
            ('PAID', 'Paid'),
        ],
        default='UNSET',
        db_index=True,
    )
    paid_at = models.DateTimeField(null=True, blank=True, db_index=True)
    
    # Priority
    priority = models.CharField(
        max_length=20,
        choices=[
            ('LOW', 'Low'),
            ('MEDIUM', 'Medium'),
            ('HIGH', 'High'),
            ('URGENT', 'Urgent'),
        ],
        default='MEDIUM'
    )
    
    # Notes
    notes = models.TextField(blank=True)
    remarks = models.TextField(blank=True, help_text='Additional remarks or observations')
    
    # Soft delete
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    search_vector = SearchVectorField(null=True, editable=False)
    history = HistoricalRecords()
    
    # Indexed for fast queries on common filters
    class Meta:
        verbose_name_plural = 'Cases'
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['company', 'case_id']),
            models.Index(fields=['company', 'verification_type']),
            models.Index(fields=['company', 'sla_deadline']),
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['company', 'payment_status']),
            models.Index(fields=['requesting_organization']),
            models.Index(fields=['is_deleted']),
            GinIndex(fields=['search_vector'], name='cases_case_search_gin'),
        ]
    
    def __str__(self):
        return f"{self.case_id} - {self.subject_name}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        Case.objects.filter(pk=self.pk).update(
            search_vector=SearchVector('case_id', 'subject_name', 'subject_email', 'subject_phone')
        )
    
    @transition(field=status, source=Status.NEW, target=Status.ASSIGNED)
    def mark_assigned(self):
        """Transition case from NEW to ASSIGNED."""

    @transition(field=status, source=[Status.ASSIGNED, Status.REOPENED], target=Status.IN_PROGRESS)
    def start_processing(self):
        """Transition case from ASSIGNED/REOPENED to IN_PROGRESS."""

    @transition(field=status, source=Status.IN_PROGRESS, target=Status.SUBMITTED)
    def submit(self):
        """Transition case from IN_PROGRESS to SUBMITTED."""

    @transition(field=status, source=Status.SUBMITTED, target=Status.APPROVED)
    def approve(self):
        """Transition case from SUBMITTED to APPROVED."""

    @transition(field=status, source=Status.APPROVED, target=Status.COMPLETED)
    def complete(self):
        """Mark case as COMPLETED."""
        from django.utils import timezone
        self.completed_at = timezone.now()

    @transition(field=status, source=Status.COMPLETED, target=Status.PAID)
    def mark_paid(self):
        """Transition case from COMPLETED to PAID."""

    @transition(
        field=status,
        source=[Status.SUBMITTED, Status.APPROVED, Status.COMPLETED, Status.PAID],
        target=Status.REOPENED,
    )
    def reopen(self):
        """Transition case to REOPENED."""


class CaseSubmission(TimeStampedModel):
    """
    Tracks case submission history and details.
    
    Tenant-scoped: Linked to case which is tenant-scoped.
    """
    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name='submissions'
    )
    submitted_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='case_submissions'
    )
    submission_date = models.DateTimeField(auto_now_add=True)
    submission_notes = models.TextField(blank=True)
    
    # Issuing authority for this submission
    issuing_authority = models.ForeignKey(
        'verification.IssuingAuthority',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='case_submissions'
    )
    
    # Reference numbers
    reference_number = models.CharField(max_length=100, blank=True)
    external_reference = models.CharField(max_length=100, blank=True)
    
    # Indexed for fast case lookups
    class Meta:
        verbose_name_plural = 'Case Submissions'
        indexes = [
            models.Index(fields=['case', 'submission_date']),
            models.Index(fields=['submitted_by']),
        ]
    
    def __str__(self):
        return f"Submission for {self.case.case_id} on {self.submission_date}"
