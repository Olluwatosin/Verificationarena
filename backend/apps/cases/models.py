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
    target_address = models.TextField(blank=True)
    target_coordinates = models.JSONField(default=dict, blank=True)
    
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
        POSTED_BY_CEO = 'POSTED_BY_CEO', 'Posted by CEO'
        ADMIN_POOL = 'ADMIN_POOL', 'Admin Pool'
        ADMIN_CLAIMED = 'ADMIN_CLAIMED', 'Admin Claimed'
        REGIONAL_POOL = 'REGIONAL_POOL', 'Regional Pool'
        OPS_CLAIMED = 'OPS_CLAIMED', 'Ops Claimed'
        FIELD_WORK = 'FIELD_WORK', 'Field Work'
        PENDING_REVIEW = 'PENDING_REVIEW', 'Pending Review'
        COMPLETED = 'COMPLETED', 'Completed'
        SENT = 'SENT', 'Sent to Client'
        PAID = 'PAID', 'Paid'
        FIELD_EXCEPTION = 'FIELD_EXCEPTION', 'Field Exception'

    # Case status using FSM
    status = FSMField(
        default=Status.POSTED_BY_CEO,
        choices=Status.choices,
        protected=True
    )
    
    # Stage 15: Global Data Structure
    class Country(models.TextChoices):
        NIGERIA = 'Nigeria', 'Nigeria'
        KENYA = 'Kenya', 'Kenya'
        SOUTH_AFRICA = 'South Africa', 'South Africa'
        GHANA = 'Ghana', 'Ghana'
        EGYPT = 'Egypt', 'Egypt'
        OTHER = 'Other', 'Other'

    country = models.CharField(
        max_length=100, 
        choices=Country.choices,
        default=Country.NIGERIA,
        db_index=True
    )
    currency = models.CharField(max_length=10, default='NGN', db_index=True)
    assigned_region = models.CharField(max_length=100, blank=True, db_index=True, help_text='Region or country this case is restricted to')
    payout_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    # Team assignment
    team = models.ForeignKey(
        'companies.Team',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cases'
    )
    
    # Admin claim
    claimed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='claimed_cases',
        help_text='Admin who claimed this case'
    )
    
    # Stage 14: Assignment
    assigned_admin = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='admin_assigned_cases',
        help_text='Admin who currently owns this case'
    )
    assigned_ops = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ops_assigned_cases',
        help_text='Ops who currently owns this case'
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
    dispatched_at = models.DateTimeField(null=True, blank=True, help_text='Exact timestamp when final report was dispatched to client')

    # Financial tracking
    client_revenue = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text='Revenue from client for this case'
    )
    freelancer_payment_amount = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text='Payment amount for freelancer'
    )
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
    
    # Client Feedback (Stage 13)
    client_rating = models.PositiveIntegerField(
        null=True, 
        blank=True,
        choices=[(i, str(i)) for i in range(1, 6)],
        help_text='Rating from 1 to 5 stars'
    )
    client_feedback = models.TextField(blank=True, help_text='Feedback from the requesting organization')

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
            models.Index(fields=['team', 'status']),
            models.Index(fields=['claimed_by']),
            GinIndex(fields=['search_vector'], name='cases_case_search_gin'),
        ]
    
    def __str__(self):
        return f"{self.case_id} - {self.subject_name}"

    def save(self, *args, **kwargs):
        if not self.sla_deadline and not self.pk:
            from django.utils import timezone
            from datetime import timedelta
            self.sla_deadline = timezone.now() + timedelta(days=10)
            
        super().save(*args, **kwargs)
        Case.objects.filter(pk=self.pk).update(
            search_vector=SearchVector('case_id', 'subject_name', 'subject_email', 'subject_phone')
        )
    
    @transition(field=status, source=Status.POSTED_BY_CEO, target=Status.ADMIN_POOL)
    def post_to_admin_pool(self):
        """Move case to global admin pool."""

    @transition(field=status, source=Status.ADMIN_POOL, target=Status.ADMIN_CLAIMED)
    def admin_claim(self):
        """Admin claims case from the global pool."""

    @transition(field=status, source=Status.ADMIN_CLAIMED, target=Status.REGIONAL_POOL)
    def post_to_regional_pool(self):
        """Admin moves case to regional pool for Ops claiming."""

    @transition(field=status, source=Status.REGIONAL_POOL, target=Status.OPS_CLAIMED)
    def ops_claim(self):
        """Ops claims case from the regional pool."""

    @transition(field=status, source=Status.OPS_CLAIMED, target=Status.FIELD_WORK)
    def mark_field_work(self):
        """Ops prepares case for freelancer assignment or marks as field work."""

    @transition(field=status, source=Status.FIELD_WORK, target=Status.PENDING_REVIEW)
    def submit_for_review(self):
        """Freelancer submits for review."""

    @transition(field=status, source=Status.PENDING_REVIEW, target=Status.FIELD_WORK)
    def return_to_field_work(self):
        """Return case to freelancer for rework."""

    @transition(field=status, source=Status.PENDING_REVIEW, target=Status.COMPLETED)
    def mark_completed(self):
        """Final approval and completion."""
        from django.utils import timezone
        self.completed_at = timezone.now()

    @transition(field=status, source=Status.COMPLETED, target=Status.SENT)
    def mark_sent(self):
        """Mark case as sent to client."""

    @transition(field=status, source=Status.SENT, target=Status.PAID)
    def mark_paid(self):
        """Mark case as paid."""
        from django.utils import timezone
        self.paid_at = timezone.now()
        self.payment_status = 'PAID'

    @transition(
        field=status,
        source=[Status.PENDING_REVIEW, Status.COMPLETED, Status.SENT, Status.PAID],
        target=Status.FIELD_WORK,
    )
    def reopen(self):
        """Reopen case for rework."""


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
    
    # Verification findings
    findings = models.JSONField(
        default=dict,
        blank=True,
        help_text='Structured verification findings and metadata'
    )
    
    # Indexed for fast case lookups
    class Meta:
        verbose_name_plural = 'Case Submissions'
        indexes = [
            models.Index(fields=['case', 'submission_date']),
            models.Index(fields=['submitted_by']),
        ]
    
    def __str__(self):
        return f"Submission for {self.case.case_id} on {self.submission_date}"
