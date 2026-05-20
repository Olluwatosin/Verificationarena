"""
apps/permissions/permissions.py

DRF permission classes for dynamic permission engine.
"""

from rest_framework import permissions

from apps.permissions.models import UserCompanyPermission


class HasPermission(permissions.BasePermission):
    """
    Base permission class that checks dynamic permissions.

    Usage in views:
        permission_classes = [HasPermission]
        required_permission = 'can_view_financial'
    """

    def _is_authenticated(self, request):
        return bool(request.user and request.user.is_authenticated)

    def _has_company_scope(self, request):
        return hasattr(request, 'company_id') and bool(request.company_id)

    def has_permission(self, request, view):
        if not self._is_authenticated(request):
            return False
        if not self._has_company_scope(request):
            return False

        required_permission = getattr(view, 'required_permission', None)
        if not required_permission:
            return True

        user_perm = UserCompanyPermission.get_active_for_request(request)
        if not user_perm:
            return False

        return user_perm.has_permission(required_permission)


class CanViewFinancial(HasPermission):
    """Permission to view financial data."""

    def has_permission(self, request, view):
        view.required_permission = 'can_view_financial'
        return super().has_permission(request, view)


class CanSetPayment(HasPermission):
    """Permission to set payment amounts."""

    def has_permission(self, request, view):
        view.required_permission = 'can_set_payment'
        return super().has_permission(request, view)


class CanMarkPaid(HasPermission):
    """Permission to mark payments as paid."""

    def has_permission(self, request, view):
        view.required_permission = 'can_mark_paid'
        return super().has_permission(request, view)


class CanExportFinancial(HasPermission):
    """Permission to export financial data."""

    def has_permission(self, request, view):
        view.required_permission = 'can_export_financial'
        return super().has_permission(request, view)


class CanAssignCase(HasPermission):
    """Permission to assign cases."""

    def has_permission(self, request, view):
        view.required_permission = 'can_assign_case'
        return super().has_permission(request, view)


class CanApproveSubmission(HasPermission):
    """Permission to approve case submissions."""

    def has_permission(self, request, view):
        view.required_permission = 'can_approve_submission'
        return super().has_permission(request, view)


class CanCompleteCase(HasPermission):
    """Permission to complete cases."""

    def has_permission(self, request, view):
        view.required_permission = 'can_complete_case'
        return super().has_permission(request, view)


class CanDeliverCase(HasPermission):
    """Permission to deliver cases."""

    def has_permission(self, request, view):
        view.required_permission = 'can_deliver_case'
        return super().has_permission(request, view)


class CanGenerateReport(HasPermission):
    """Permission to generate reports."""

    def has_permission(self, request, view):
        view.required_permission = 'can_generate_report'
        return super().has_permission(request, view)


class CanViewDocuments(HasPermission):
    """Permission to view documents."""

    def has_permission(self, request, view):
        view.required_permission = 'can_view_documents'
        return super().has_permission(request, view)


class CanUploadDocuments(HasPermission):
    """Permission to upload documents."""

    def has_permission(self, request, view):
        view.required_permission = 'can_upload_documents'
        return super().has_permission(request, view)


class CanReopenCase(HasPermission):
    """Permission to reopen closed cases."""

    def has_permission(self, request, view):
        view.required_permission = 'can_reopen_case'
        return super().has_permission(request, view)


class CanCreateCase(HasPermission):
    """Permission to create cases."""

    def has_permission(self, request, view):
        view.required_permission = 'can_create_case'
        return super().has_permission(request, view)


class CanClaimCase(HasPermission):
    """Permission to claim cases."""

    def has_permission(self, request, view):
        view.required_permission = 'can_claim_case'
        return super().has_permission(request, view)


class CanManageUsers(HasPermission):
    """Permission to manage users."""

    def has_permission(self, request, view):
        view.required_permission = 'can_manage_users'
        return super().has_permission(request, view)


class CanManagePermissions(HasPermission):
    """Permission to manage permissions."""

    def has_permission(self, request, view):
        view.required_permission = 'can_manage_permissions'
        return super().has_permission(request, view)


class CanViewAudit(HasPermission):
    """Permission to view audit logs."""

    def has_permission(self, request, view):
        view.required_permission = 'can_view_audit'
        return super().has_permission(request, view)


class HasAnyPermission(HasPermission):
    """Check if user has ANY of the specified permissions."""

    def has_permission(self, request, view):
        if not self._is_authenticated(request):
            return False
        if not self._has_company_scope(request):
            return False

        required_permissions = getattr(view, 'required_permissions', [])
        if not required_permissions:
            return True

        user_perm = UserCompanyPermission.get_active_for_request(request)
        if not user_perm:
            return False

        return any(user_perm.has_permission(name) for name in required_permissions)


class HasAllPermissions(HasPermission):
    """Check if user has ALL of the specified permissions."""

    def has_permission(self, request, view):
        if not self._is_authenticated(request):
            return False
        if not self._has_company_scope(request):
            return False

        required_permissions = getattr(view, 'required_permissions', [])
        if not required_permissions:
            return True

        user_perm = UserCompanyPermission.get_active_for_request(request)
        if not user_perm:
            return False

        return all(user_perm.has_permission(name) for name in required_permissions)
