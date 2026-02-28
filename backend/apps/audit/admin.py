"""
apps/audit/admin.py

Django admin configuration for Audit models.
"""

from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin interface for AuditLog model."""
    list_display = ['action', 'entity_type', 'entity_id', 'user', 'company', 'created_at']
    list_filter = ['action', 'entity_type', 'company', 'created_at']
    search_fields = ['entity_id', 'description', 'user__email', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['company', 'user']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Action Information', {
            'fields': ('action', 'entity_type', 'entity_id')
        }),
        ('User & Company', {
            'fields': ('user', 'company')
        }),
        ('Changes', {
            'fields': ('old_value', 'new_value', 'description')
        }),
        ('Context', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
