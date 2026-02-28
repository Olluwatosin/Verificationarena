"""
apps/companies/admin.py

Django admin configuration for Company models.
"""

from django.contrib import admin
from .models import Company, RequestingOrganization


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    """Admin interface for Company model."""
    list_display = ['name', 'slug', 'email', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'slug', 'email']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(RequestingOrganization)
class RequestingOrganizationAdmin(admin.ModelAdmin):
    """Admin interface for RequestingOrganization model."""
    list_display = ['name', 'code', 'company', 'email', 'is_active', 'created_at']
    list_filter = ['company', 'is_active', 'created_at']
    search_fields = ['name', 'code', 'email', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['company']
