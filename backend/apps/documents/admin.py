"""
apps/documents/admin.py

Django admin configuration for Document model.
"""

from django.contrib import admin

from .models import Document


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """Admin interface for Document model."""
    list_display = ['file_name', 'company', 'case', 'document_type', 'uploaded_by', 'is_verified', 'created_at']
    list_filter = ['company', 'document_type', 'is_verified', 'is_deleted', 'created_at']
    search_fields = ['file_name', 'company__name', 'case__case_id', 'description']
    readonly_fields = ['id', 'file_size', 'file_type', 'metadata', 'created_at', 'updated_at', 'verified_at']
    autocomplete_fields = ['company', 'case', 'uploaded_by', 'verified_by']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Document Information', {
            'fields': ('company', 'case', 'file', 'file_name', 'file_size', 'file_type', 'document_type', 'metadata')
        }),
        ('Upload Details', {
            'fields': ('uploaded_by', 'description')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verified_at', 'verified_by')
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
