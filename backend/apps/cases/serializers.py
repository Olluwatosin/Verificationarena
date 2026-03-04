"""Serializers for case API."""

from rest_framework import serializers

from apps.cases.models import Case


class CaseSerializer(serializers.ModelSerializer):
    """Serializer for case list/retrieve operations."""
    
    company_name = serializers.CharField(source='company.name', read_only=True)
    verification_type_name = serializers.CharField(source='verification_type.name', read_only=True)
    requesting_organization_name = serializers.CharField(source='requesting_organization.name', read_only=True)
    assigned_to_name = serializers.SerializerMethodField()
    team_name = serializers.CharField(source='team.name', read_only=True)
    claimed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Case
        fields = [
            'id',
            'case_id',
            'company',
            'company_name',
            'requesting_organization',
            'requesting_organization_name',
            'verification_type',
            'verification_type_name',
            'subject_name',
            'subject_email',
            'subject_phone',
            'subject_country',
            'subject_state',
            'verification_mode',
            'status',
            'team',
            'team_name',
            'claimed_by',
            'claimed_by_name',
            'assigned_to',
            'assigned_to_name',
            'sla_deadline',
            'is_overdue',
            'completed_at',
            'client_revenue',
            'freelancer_payment_amount',
            'payment_status',
            'priority',
            'notes',
            'remarks',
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
    
    def get_assigned_to_name(self, obj):
        if obj.assigned_to:
            return f"{obj.assigned_to.first_name} {obj.assigned_to.last_name}".strip()
        return None

    def get_claimed_by_name(self, obj):
        if obj.claimed_by:
            return f"{obj.claimed_by.first_name} {obj.claimed_by.last_name}".strip()
        return None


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
            'subject_country',
            'subject_state',
            'verification_mode',
            'team',
            'priority',
            'notes',
            'remarks',
        ]


class CaseAssignSerializer(serializers.Serializer):
    """Serializer for assignment action."""

    assignee_id = serializers.UUIDField()


class CaseTransitionSerializer(serializers.Serializer):
    """Serializer for transition action."""

    status = serializers.ChoiceField(choices=Case.Status.choices)
