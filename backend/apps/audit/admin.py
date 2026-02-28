"""
apps/audit/admin.py

Django admin configuration for Audit models.
"""

from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin interface for AuditLog model."""
    list_display = ['action', 'target_type', 'target_id', 'actor', 'company', 'created_at']
    list_filter = ['action', 'target_type', 'company', 'created_at']
    search_fields = ['target_id', 'actor__email', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['company', 'actor']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Action Information', {
            'fields': ('action', 'target_type', 'target_id')
        }),
        ('User & Company', {
            'fields': ('actor', 'company')
        }),
        ('Metadata', {
            'fields': ('metadata',),
        }),
        ('Timestamps', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
