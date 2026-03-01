"""
apps/reports/admin.py

Admin configuration for report request lifecycle records.
"""

from django.contrib import admin

from apps.reports.models import ReportRequest


@admin.register(ReportRequest)
class ReportRequestAdmin(admin.ModelAdmin):
    """
    Read-oriented admin for report request monitoring.
    """

    list_display = ['case', 'company', 'requested_by', 'status', 'generated_at', 'created_at']
    list_filter = ['status', 'company', 'created_at']
    search_fields = ['case__case_id', 'company__name', 'requested_by__email']
    readonly_fields = ['id', 'created_at', 'updated_at', 'generated_at']
    autocomplete_fields = ['company', 'case', 'requested_by', 'output_document']
from django.contrib import admin
