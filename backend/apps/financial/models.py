"""Financial tracking, payment audit logs, and aggregate summaries."""

from django.db import models
from simple_history.models import HistoricalRecords

from apps.core.models import TimeStampedModel


class PaymentAuditLog(TimeStampedModel):
    """Audit trail for all payment changes."""

    class Action(models.TextChoices):
        SET = 'set', 'Set'
        EDITED = 'edited', 'Edited'
        MARKED_PAID = 'marked_paid', 'Marked Paid'

    changed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='payment_audit_actions',
    )
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='payment_logs',
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='payment_logs',
    )
    old_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    new_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    action = models.CharField(max_length=20, choices=Action.choices, db_index=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name_plural = 'Payment Audit Logs'
        indexes = [
            models.Index(fields=['company', 'timestamp']),
            models.Index(fields=['company', 'action']),
            models.Index(fields=['case', 'timestamp']),
            models.Index(fields=['changed_by', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.case.case_id} - {self.action}"


class Transaction(TimeStampedModel):
    """
    Comprehensive financial ledger entry for a case.
    
    Supports revenue and payout tracking with CEO approval workflow.
    """
    class TransactionType(models.TextChoices):
        REVENUE = 'REVENUE', 'Revenue'
        PAYOUT = 'PAYOUT', 'Payout'

    class Status(models.TextChoices):
        AWAITING_CEO_APPROVAL = 'AWAITING_CEO_APPROVAL', 'Awaiting CEO Approval'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
        COMPLETED = 'COMPLETED', 'Completed'

    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
        db_index=True
    )
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.AWAITING_CEO_APPROVAL,
        db_index=True
    )
    created_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_transactions'
    )
    approved_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_transactions'
    )
    history = HistoricalRecords()

    class Meta:
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['company', 'transaction_type']),
            models.Index(fields=['case', 'transaction_type']),
        ]

    def __str__(self):
        return f"{self.transaction_type} - {self.amount} ({self.status})"


class FinancialSummary(TimeStampedModel):
    """
    Cached monthly company-scoped financial summary for dashboards/reports.
    """

    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='financial_summaries',
    )
    year = models.PositiveIntegerField(db_index=True)
    month = models.PositiveSmallIntegerField(db_index=True)
    transaction_count = models.PositiveIntegerField(default=0)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        verbose_name_plural = 'Financial Summaries'
        unique_together = [['company', 'year', 'month']]
        indexes = [
            models.Index(fields=['company', 'year', 'month']),
            models.Index(fields=['year', 'month']),
        ]

    def __str__(self):
        return f"{self.company.name} {self.year}-{self.month:02d}: {self.total_amount}"
