"""
apps/verification/admin.py

Django admin configuration for Verification models.
"""

from django.contrib import admin
from .models import VerificationType, IssuingAuthority


@admin.register(VerificationType)
class VerificationTypeAdmin(admin.ModelAdmin):
    """Admin interface for VerificationType model."""
    list_display = ['name', 'code', 'default_sla_hours', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(IssuingAuthority)
class IssuingAuthorityAdmin(admin.ModelAdmin):
    """Admin interface for IssuingAuthority model."""
    list_display = ['name', 'code', 'authority_type', 'country', 'is_active', 'created_at']
    list_filter = ['authority_type', 'country', 'is_active', 'created_at']
    search_fields = ['name', 'code', 'country']
    readonly_fields = ['id', 'created_at', 'updated_at']
