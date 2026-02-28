"""
apps/cases/models.py

Case management models with FSM for status transitions.
"""

from django.db import models
from django_fsm import FSMField, transition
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
    
    # Case status using FSM
    status = FSMField(
        default='DRAFT',
        choices=[
            ('DRAFT', 'Draft'),
            ('SUBMITTED', 'Submitted'),
            ('IN_PROGRESS', 'In Progress'),
            ('PENDING_INFO', 'Pending Information'),
            ('COMPLETED', 'Completed'),
            ('CANCELLED', 'Cancelled'),
        ],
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
    
    # Soft delete
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    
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
            models.Index(fields=['requesting_organization']),
            models.Index(fields=['is_deleted']),
        ]
    
    def __str__(self):
        return f"{self.case_id} - {self.subject_name}"
    
    @transition(field=status, source='DRAFT', target='SUBMITTED')
    def submit(self):
        """Transition case from DRAFT to SUBMITTED."""
        pass
    
    @transition(field=status, source='SUBMITTED', target='IN_PROGRESS')
    def start_processing(self):
        """Transition case from SUBMITTED to IN_PROGRESS."""
        pass
    
    @transition(field=status, source='IN_PROGRESS', target='PENDING_INFO')
    def request_info(self):
        """Transition case to PENDING_INFO when more information is needed."""
        pass
    
    @transition(field=status, source='PENDING_INFO', target='IN_PROGRESS')
    def resume_processing(self):
        """Resume processing after receiving requested information."""
        pass
    
    @transition(field=status, source='IN_PROGRESS', target='COMPLETED')
    def complete(self):
        """Mark case as COMPLETED."""
        from django.utils import timezone
        self.completed_at = timezone.now()
    
    @transition(field=status, source=['DRAFT', 'SUBMITTED', 'IN_PROGRESS', 'PENDING_INFO'], target='CANCELLED')
    def cancel(self):
        """Cancel the case."""
        pass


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
