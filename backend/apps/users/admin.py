"""
apps/users/admin.py

Django admin configuration for User model.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Admin interface for custom User model.
    """
    list_display = ['username', 'email', 'company', 'is_active', 'is_staff']
    list_filter = ['is_active', 'is_staff', 'company']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Company Information', {'fields': ('company', 'phone')}),
    )
