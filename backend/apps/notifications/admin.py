"""
apps/notifications/admin.py

Django admin configuration for Notification models.
"""

from django.contrib import admin
from .models import NotificationLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    """Admin interface for NotificationLog model."""
    list_display = ['notification_type', 'recipient', 'company', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'company', 'created_at']
    search_fields = ['title', 'message', 'recipient__email', 'company__name']
    readonly_fields = ['id', 'created_at', 'updated_at']
    autocomplete_fields = ['company', 'recipient']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Notification Information', {
            'fields': ('notification_type', 'company', 'recipient')
        }),
        ('Content', {
            'fields': ('title', 'message')
        }),
        ('State', {
            'fields': ('is_read',)
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('System', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
