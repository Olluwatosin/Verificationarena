"""
apps/permissions/admin.py

Django admin configuration for Permission models.
"""

from django.contrib import admin
from .models import UserCompanyPermission


@admin.register(UserCompanyPermission)
class UserCompanyPermissionAdmin(admin.ModelAdmin):
    """Admin interface for UserCompanyPermission model."""
    list_display = ['user', 'company', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'company', 'is_active', 'created_at']
    search_fields = ['user__email', 'user__username', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['user', 'company']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'company', 'role', 'is_active')
        }),
        ('Permissions', {
            'fields': (
                'can_create_cases',
                'can_edit_cases',
                'can_delete_cases',
                'can_assign_cases',
                'can_view_financial',
                'can_manage_users',
                'can_view_reports',
                'can_export_data',
            )
        }),
        ('Timestamps', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
