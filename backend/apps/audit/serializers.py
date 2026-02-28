"""
apps/audit/serializers.py

Serializers for read-only audit log API responses.
"""

from rest_framework import serializers

from apps.audit.models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """
    Read serializer for immutable audit entries.
    """

    actor_email = serializers.EmailField(source='actor.email', read_only=True)

    class Meta:
        model = AuditLog
        fields = [
            'id',
            'company',
            'actor',
            'actor_email',
            'action',
            'target_type',
            'target_id',
            'metadata',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields
