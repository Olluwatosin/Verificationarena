"""
apps/permissions/admin.py

Django admin configuration for permission models.
"""

from django.contrib import admin
from django.core.exceptions import PermissionDenied

from apps.core.middleware import set_current_user
from .models import UserCompanyPermission


@admin.register(UserCompanyPermission)
class UserCompanyPermissionAdmin(admin.ModelAdmin):
    """Admin interface for company-scoped dynamic permissions."""

    list_display = [
        'user',
        'company',
        'role',
        'is_active',
        'can_view_financial',
        'can_assign_case',
        'can_generate_report',
        'updated_at',
    ]
    list_filter = ['company', 'role', 'is_active', 'created_at', 'updated_at']
    search_fields = ['user__email', 'user__username', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['user', 'company']

    fieldsets = (
        ('Basic Information', {'fields': ('user', 'company', 'role', 'is_active')}),
        (
            'Financial Permissions',
            {
                'fields': (
                    'can_view_financial',
                    'can_set_payment',
                    'can_mark_paid',
                    'can_export_financial',
                )
            },
        ),
        (
            'Case Permissions',
            {
                'fields': (
                    'can_assign_case',
                    'can_approve_submission',
                    'can_reopen_case',
                )
            },
        ),
        ('Report Permissions', {'fields': ('can_generate_report',)}),
        (
            'Metadata',
            {
                'fields': ('id', 'created_at', 'updated_at'),
                'classes': ('collapse',),
            },
        ),
    )

    def get_queryset(self, request):
        """Enforce company-scoped admin visibility for non-superusers."""
        qs = super().get_queryset(request).select_related('user', 'company')
        if request.user.is_superuser:
            return qs
        if not request.user.company_id:
            return qs.none()
        return qs.filter(company_id=request.user.company_id)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Restrict selectable user/company relations to current company scope."""
        if not request.user.is_superuser and request.user.company_id:
            if db_field.name == 'company':
                kwargs['queryset'] = db_field.remote_field.model.objects.filter(
                    id=request.user.company_id
                )
            if db_field.name == 'user':
                kwargs['queryset'] = db_field.remote_field.model.objects.filter(
                    company_id=request.user.company_id
                )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        """Set actor for audit logging and enforce company scope on write."""
        if not request.user.is_superuser:
            if not request.user.company_id:
                raise PermissionDenied('You are not assigned to a company.')
            if obj.company_id and str(obj.company_id) != str(request.user.company_id):
                raise PermissionDenied('Cannot modify permissions outside your company.')
            obj.company_id = request.user.company_id

        set_current_user(request.user)
        try:
            super().save_model(request, obj, form, change)
        finally:
            set_current_user(None)

    def delete_model(self, request, obj):
        """Set actor for audit logging before delete."""
        set_current_user(request.user)
        try:
            super().delete_model(request, obj)
        finally:
            set_current_user(None)

    def delete_queryset(self, request, queryset):
        """Set actor for audit logging before bulk delete."""
        set_current_user(request.user)
        try:
            for obj in queryset:
                obj.delete()
        finally:
            set_current_user(None)
