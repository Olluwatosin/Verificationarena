"""
apps/financial/models.py

Financial tracking and payment audit logs.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class PaymentAuditLog(TimeStampedModel):
    """
    Audit trail for all payment-related activities.
    
    Tenant-scoped: Linked to case which is tenant-scoped.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='payment_logs'
    )
    case = models.ForeignKey(
        'cases.Case',
        on_delete=models.CASCADE,
        related_name='payment_logs',
        null=True,
        blank=True
    )
    
    # Transaction details
    transaction_id = models.CharField(max_length=100, unique=True, db_index=True)
    transaction_type = models.CharField(
        max_length=50,
        choices=[
            ('PAYMENT', 'Payment'),
            ('REFUND', 'Refund'),
            ('ADJUSTMENT', 'Adjustment'),
            ('CREDIT', 'Credit'),
        ]
    )
    
    # Amount
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    
    # Payment method
    payment_method = models.CharField(
        max_length=50,
        choices=[
            ('CARD', 'Credit/Debit Card'),
            ('BANK_TRANSFER', 'Bank Transfer'),
            ('WALLET', 'Digital Wallet'),
            ('CASH', 'Cash'),
            ('OTHER', 'Other'),
        ]
    )
    
    # Status
    status = models.CharField(
        max_length=50,
        choices=[
            ('PENDING', 'Pending'),
            ('COMPLETED', 'Completed'),
            ('FAILED', 'Failed'),
            ('CANCELLED', 'Cancelled'),
            ('REFUNDED', 'Refunded'),
        ]
    )
    
    # References
    payment_reference = models.CharField(max_length=255, blank=True)
    external_reference = models.CharField(max_length=255, blank=True)
    
    # Metadata
    description = models.TextField(blank=True)
    processed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='processed_payments'
    )
    processed_at = models.DateTimeField(null=True, blank=True)
    
    # Additional data (JSON for flexibility)
    metadata = models.JSONField(default=dict, blank=True)
    
    # Indexed for fast financial queries
    class Meta:
        verbose_name_plural = 'Payment Audit Logs'
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['company', 'status']),
            models.Index(fields=['case']),
            models.Index(fields=['transaction_id']),
            models.Index(fields=['transaction_type']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.transaction_id} - {self.amount} {self.currency}"
