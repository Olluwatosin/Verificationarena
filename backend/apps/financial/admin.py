"""
apps/financial/admin.py

Django admin configuration for Financial models.
"""

from django.contrib import admin
from .models import PaymentAuditLog, FinancialSummary


@admin.register(PaymentAuditLog)
class PaymentAuditLogAdmin(admin.ModelAdmin):
    """Admin interface for PaymentAuditLog model."""
    list_display = ['transaction_id', 'company', 'transaction_type', 'amount', 'currency', 'status', 'created_at']
    list_filter = ['transaction_type', 'status', 'payment_method', 'company', 'created_at']
    search_fields = ['transaction_id', 'payment_reference', 'external_reference', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'processed_at']
    autocomplete_fields = ['company', 'case', 'processed_by']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Transaction Information', {
            'fields': ('transaction_id', 'company', 'case', 'transaction_type')
        }),
        ('Amount', {
            'fields': ('amount', 'currency')
        }),
        ('Payment Details', {
            'fields': ('payment_method', 'status', 'payment_reference', 'external_reference')
        }),
        ('Processing', {
            'fields': ('processed_by', 'processed_at', 'description')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(FinancialSummary)
class FinancialSummaryAdmin(admin.ModelAdmin):
    """Admin interface for monthly financial summaries."""
    list_display = ['company', 'year', 'month', 'transaction_count', 'total_amount', 'updated_at']
    list_filter = ['year', 'month', 'company']
    search_fields = ['company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['company']
