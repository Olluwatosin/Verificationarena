"""
apps/permissions/serializers.py

Serializers for permission management.
"""

from rest_framework import serializers

from apps.permissions.models import UserCompanyPermission
from apps.users.models import User


class UserCompanyPermissionSerializer(serializers.ModelSerializer):
    """Serializer for UserCompanyPermission model."""

    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.SerializerMethodField()
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = UserCompanyPermission
        fields = [
            'id',
            'user',
            'user_email',
            'user_name',
            'company',
            'company_name',
            'role',
            'can_view_financial',
            'can_set_payment',
            'can_mark_paid',
            'can_export_financial',
            'can_create_case',
            'can_claim_case',
            'can_assign_case',
            'can_approve_submission',
            'can_complete_case',
            'can_deliver_case',
            'can_reopen_case',
            'can_generate_report',
            'can_view_documents',
            'can_upload_documents',
            'can_manage_users',
            'can_manage_permissions',
            'can_view_audit',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_user_name(self, obj):
        """Get user's full name."""
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username

    def validate(self, data):
        """Enforce company-scoped access for permission objects."""
        request = self.context.get('request')
        if not request:
            return data

        if not hasattr(request, 'company_id') or not request.company_id:
            raise serializers.ValidationError('Company scope is required')

        company = data.get('company')
        if company and str(company.id) != str(request.company_id):
            raise serializers.ValidationError(
                'Cannot manage permissions for users outside your company'
            )

        user = data.get('user')
        if user and str(user.company_id) != str(request.company_id):
            raise serializers.ValidationError(
                'Cannot manage permissions for users outside your company'
            )

        return data


class UserCompanyPermissionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating UserCompanyPermission."""

    user_email = serializers.EmailField(write_only=True)

    class Meta:
        model = UserCompanyPermission
        fields = [
            'user_email',
            'role',
            'can_view_financial',
            'can_set_payment',
            'can_mark_paid',
            'can_export_financial',
            'can_create_case',
            'can_claim_case',
            'can_assign_case',
            'can_approve_submission',
            'can_complete_case',
            'can_deliver_case',
            'can_reopen_case',
            'can_generate_report',
            'can_view_documents',
            'can_upload_documents',
            'can_manage_users',
            'can_manage_permissions',
            'can_view_audit',
            'is_active',
        ]

    def _request_company_id(self):
        request = self.context.get('request')
        if not request or not hasattr(request, 'company_id') or not request.company_id:
            raise serializers.ValidationError('Company scope is required')
        return str(request.company_id)

    def validate_user_email(self, value):
        """Validate that user exists and belongs to current company scope."""
        try:
            user = User.objects.get(email=value)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError('User with this email does not exist') from exc

        company_id = self._request_company_id()
        if str(user.company_id) != company_id:
            raise serializers.ValidationError(
                'Cannot manage permissions for users outside your company'
            )

        return value

    def create(self, validated_data):
        """Create or update permission with company from request context."""
        user_email = validated_data.pop('user_email')
        user = User.objects.get(email=user_email)
        company_id = self._request_company_id()

        permission, _ = UserCompanyPermission.objects.update_or_create(
            user=user,
            company_id=company_id,
            defaults=validated_data,
        )
        return permission


class UserCompanyPermissionUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating UserCompanyPermission."""

    class Meta:
        model = UserCompanyPermission
        fields = [
            'role',
            'can_view_financial',
            'can_set_payment',
            'can_mark_paid',
            'can_export_financial',
            'can_create_case',
            'can_claim_case',
            'can_assign_case',
            'can_approve_submission',
            'can_complete_case',
            'can_deliver_case',
            'can_reopen_case',
            'can_generate_report',
            'can_view_documents',
            'can_upload_documents',
            'can_manage_users',
            'can_manage_permissions',
            'can_view_audit',
            'is_active',
        ]
