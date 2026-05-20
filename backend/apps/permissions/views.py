"""
apps/permissions/views.py

Views for permission management.
"""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.permissions.models import UserCompanyPermission
from apps.permissions.permissions import CanManagePermissions
from apps.permissions.serializers import (
    UserCompanyPermissionCreateSerializer,
    UserCompanyPermissionSerializer,
    UserCompanyPermissionUpdateSerializer,
)


class UserCompanyPermissionViewSet(viewsets.ModelViewSet):
    """
    Manage user permissions inside current request company scope.

    Multi-tenancy enforcement:
    - list/retrieve/update/delete are restricted by company_id from request
    - create is restricted to users inside the same company
    """

    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        """
        Secure sensitive actions with CanManagePermissions.
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'activate', 'deactivate']:
            return [IsAuthenticated(), CanManagePermissions()]
        return [permission() for permission in self.permission_classes]

    def get_queryset(self):
        """Return permissions only for current request company context."""
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return UserCompanyPermission.objects.none()

        return UserCompanyPermission.objects.filter(
            company_id=self.request.company_id
        ).select_related('user', 'company').order_by('-created_at')

    def get_serializer_class(self):
        """Return serializer class based on action."""
        if self.action == 'create':
            return UserCompanyPermissionCreateSerializer
        if self.action in ['update', 'partial_update']:
            return UserCompanyPermissionUpdateSerializer
        return UserCompanyPermissionSerializer

    def perform_create(self, serializer):
        serializer.save()

    def perform_update(self, serializer):
        serializer.save()

    @action(detail=False, methods=['get'])
    def my_permissions(self, request):
        """Return current user's active permission in current company scope."""
        permission = UserCompanyPermission.get_active_for_request(request)
        if not permission:
            return Response(
                {'error': 'No permissions found for your account'},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(permission)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a user's permission record."""
        permission = self.get_object()
        permission.is_active = True
        permission.save()
        return Response({'message': 'Permission activated successfully'})

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a user's permission record."""
        permission = self.get_object()
        permission.is_active = False
        permission.save()
        return Response({'message': 'Permission deactivated successfully'})

    @action(detail=False, methods=['get'])
    def roles(self, request):
        """Return available role choices."""
        role_field = UserCompanyPermission._meta.get_field('role')
        roles = [{'value': value, 'label': label} for value, label in role_field.choices]
        return Response(roles)

    @action(detail=False, methods=['get'])
    def feature_flags(self, request):
        """Return available feature flags used by dynamic permission checks."""
        descriptions = {
            'can_view_financial': 'View financial data',
            'can_set_payment': 'Set payment amounts',
            'can_mark_paid': 'Mark payments as paid',
            'can_export_financial': 'Export financial data',
            'can_create_case': 'Create new verification cases',
            'can_claim_case': 'Claim and prepare cases',
            'can_assign_case': 'Assign cases to users',
            'can_approve_submission': 'Approve case submissions',
            'can_complete_case': 'Final approval and completion',
            'can_deliver_case': 'Mark as delivered to client',
            'can_generate_report': 'Generate reports',
            'can_view_documents': 'View and download documents',
            'can_upload_documents': 'Upload new documents',
            'can_reopen_case': 'Reopen closed cases',
            'can_manage_users': 'Manage company users',
            'can_manage_permissions': 'Manage user permissions',
            'can_view_audit': 'View audit logs',
        }
        flags = [
            {'name': name, 'description': descriptions.get(name, '')}
            for name in UserCompanyPermission.FEATURE_FLAG_FIELDS
        ]
        return Response(flags)
