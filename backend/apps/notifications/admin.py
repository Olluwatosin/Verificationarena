"""
apps/notifications/admin.py

Django admin configuration for Notification models.
"""

from django.contrib import admin
from .models import NotificationLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    """Admin interface for NotificationLog model."""
    list_display = ['notification_type', 'recipient_email', 'subject', 'status', 'sent_at', 'created_at']
    list_filter = ['notification_type', 'status', 'company', 'created_at']
    search_fields = ['subject', 'recipient_email', 'recipient_phone', 'message']
    readonly_fields = ['id', 'created_at', 'updated_at', 'sent_at', 'delivered_at', 'read_at']
    autocomplete_fields = ['company', 'recipient', 'related_case']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Notification Information', {
            'fields': ('notification_type', 'company', 'recipient', 'related_case')
        }),
        ('Content', {
            'fields': ('subject', 'message')
        }),
        ('Delivery Details', {
            'fields': ('recipient_email', 'recipient_phone', 'status')
        }),
        ('Timestamps', {
            'fields': ('sent_at', 'delivered_at', 'read_at')
        }),
        ('Error Tracking', {
            'fields': ('error_message', 'retry_count'),
            'classes': ('collapse',)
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
