"""Serializers for notification APIs."""

from rest_framework import serializers

from apps.notifications.models import NotificationLog


class NotificationLogSerializer(serializers.ModelSerializer):
    """Serializer for in-app notification list/read views."""

    class Meta:
        model = NotificationLog
        fields = [
            'id',
            'notification_type',
            'title',
            'message',
            'is_read',
            'metadata',
            'created_at',
        ]
        read_only_fields = fields
