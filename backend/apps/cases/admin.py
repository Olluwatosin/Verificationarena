"""
apps/cases/admin.py

Django admin configuration for Case models.
"""

from django.contrib import admin
from .models import Case, CaseSubmission


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    """Admin interface for Case model."""
    list_display = ['case_id', 'subject_name', 'company', 'status', 'priority', 'sla_deadline', 'created_at']
    list_filter = ['status', 'priority', 'company', 'verification_type', 'is_overdue', 'created_at']
    search_fields = ['case_id', 'subject_name', 'subject_email', 'company__name']
    readonly_fields = ['id', 'case_id', 'created_at', 'updated_at', 'completed_at']
    autocomplete_fields = ['company', 'requesting_organization', 'verification_type', 'assigned_to']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Case Information', {
            'fields': ('case_id', 'company', 'requesting_organization', 'verification_type')
        }),
        ('Subject Details', {
            'fields': ('subject_name', 'subject_email', 'subject_phone')
        }),
        ('Status & Assignment', {
            'fields': ('status', 'priority', 'assigned_to')
        }),
        ('SLA Tracking', {
            'fields': ('sla_deadline', 'is_overdue', 'completed_at')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Soft Delete', {
            'fields': ('is_deleted', 'deleted_at'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CaseSubmission)
class CaseSubmissionAdmin(admin.ModelAdmin):
    """Admin interface for CaseSubmission model."""
    list_display = ['case', 'submitted_by', 'submission_date', 'issuing_authority']
    list_filter = ['submission_date', 'issuing_authority']
    search_fields = ['case__case_id', 'reference_number', 'external_reference']
    readonly_fields = ['id', 'submission_date', 'created_at', 'updated_at']
    autocomplete_fields = ['case', 'submitted_by', 'issuing_authority']
    date_hierarchy = 'submission_date'
