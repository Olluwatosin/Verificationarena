"""Serializers for case API."""

from rest_framework import serializers

from apps.cases.models import Case


class CaseSerializer(serializers.ModelSerializer):
    """Serializer for case list/retrieve operations."""

    class Meta:
        model = Case
        fields = [
            'id',
            'case_id',
            'company',
            'requesting_organization',
            'verification_type',
            'subject_name',
            'subject_email',
            'subject_phone',
            'status',
            'assigned_to',
            'sla_deadline',
            'is_overdue',
            'completed_at',
            'priority',
            'notes',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'company',
            'status',
            'sla_deadline',
            'is_overdue',
            'completed_at',
            'created_at',
            'updated_at',
        ]


class CaseCreateSerializer(serializers.ModelSerializer):
    """Serializer for case creation requests."""

    class Meta:
        model = Case
        fields = [
            'case_id',
            'requesting_organization',
            'verification_type',
            'subject_name',
            'subject_email',
            'subject_phone',
            'priority',
            'notes',
        ]


class CaseAssignSerializer(serializers.Serializer):
    """Serializer for assignment action."""

    assignee_id = serializers.UUIDField()


class CaseTransitionSerializer(serializers.Serializer):
    """Serializer for transition action."""

    status = serializers.ChoiceField(choices=Case.Status.choices)
