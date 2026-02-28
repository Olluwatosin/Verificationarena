"""
apps/financial/admin.py

Django admin configuration for Financial models.
"""

from django.contrib import admin
from .models import PaymentAuditLog, FinancialSummary


@admin.register(PaymentAuditLog)
class PaymentAuditLogAdmin(admin.ModelAdmin):
    """Admin interface for PaymentAuditLog model."""
    list_display = ['case', 'company', 'changed_by', 'old_amount', 'new_amount', 'action', 'timestamp']
    list_filter = ['action', 'company', 'timestamp']
    search_fields = ['case__case_id', 'changed_by__email', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at', 'timestamp']
    autocomplete_fields = ['company', 'case', 'changed_by']
    date_hierarchy = 'timestamp'
    
    fieldsets = (
        ('Payment Change', {
            'fields': ('company', 'case', 'changed_by', 'action')
        }),
        ('Amounts', {
            'fields': ('old_amount', 'new_amount'),
        }),
        ('System', {
            'fields': ('id', 'timestamp', 'created_at', 'updated_at'),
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
