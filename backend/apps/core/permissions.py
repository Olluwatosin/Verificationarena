"""
apps/core/permissions.py

Custom permission classes for VeriFlow.
Enforces company-scoped access and role-based permissions.
"""

from rest_framework import permissions
from apps.permissions.models import UserCompanyPermission
import logging

logger = logging.getLogger(__name__)


class IsCEO(permissions.BasePermission):
    """
    Permission to only allow CEO users.
    """
    message = 'You do not have CEO permissions to perform this action.'
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        return getattr(request.user, 'is_ceo', False) or request.user.is_superuser


class IsCompanyMember(permissions.BasePermission):
    """
    Permission to check if user belongs to a company.
    
    Used for endpoints that require company membership.
    """
    message = 'You must be a member of a company to access this resource.'
    
    def has_permission(self, request, view):
        """
        Check if user has company membership.
        
        Args:
            request: Django request object
            view: DRF view object
            
        Returns:
            bool: True if user has company_id
        """
        if not request.user or not request.user.is_authenticated:
            logger.debug(f"IsCompanyMember: User not authenticated")
            return False
        
        # Superusers and CEOs always have access
        if request.user.is_superuser or getattr(request.user, 'is_ceo', False):
            logger.debug(f"IsCompanyMember: Access granted (superuser/CEO)")
            return True
        
        # Check if user has company_id
        has_company = hasattr(request, 'company_id') and request.company_id is not None
        logger.debug(f"IsCompanyMember: user={request.user.email}, has_company_id={has_company}, company_id={getattr(request, 'company_id', 'NOT_SET')}")
        return has_company


class HasFeaturePermission(permissions.BasePermission):
    """
    Permission to check specific company feature flags.
    
    Usage in views:
        permission_classes = [HasFeaturePermission]
        required_permission = 'can_assign_case'
    """
    message = 'You do not have permission to perform this action.'
    
    def has_permission(self, request, view):
        """
        Check if user has required company permission flag.
        
        Args:
            request: Django request object
            view: DRF view object
            
        Returns:
            bool: True if user has required permission
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superusers and CEOs always have access
        if request.user.is_superuser or getattr(request.user, 'is_ceo', False):
            return True
        
        # Get required permission from view
        required_permission = getattr(view, 'required_permission', None)
        if not required_permission:
            return True  # No specific permission required
        
        # Check if user has company_id
        if not hasattr(request, 'company_id') or not request.company_id:
            return False
        
        # Get user's company permission
        try:
            user_perm_obj = UserCompanyPermission.objects.get(
                user=request.user,
                company_id=request.company_id,
                is_active=True
            )
            
            # Check if user has the required permission
            return user_perm_obj.has_permission(required_permission)
            
        except UserCompanyPermission.DoesNotExist:
            return False

# Alias for backward compatibility if needed
HasCompanyPermission = HasFeaturePermission


class CanAssignCase(HasFeaturePermission):
    """Permission to assign cases."""
    required_permission = 'can_assign_case'


class CanViewFinancial(HasFeaturePermission):
    """Permission to view financial data."""
    required_permission = 'can_view_financial'


class CanApproveSubmission(HasFeaturePermission):
    """Permission to approve case submissions."""
    required_permission = 'can_approve_submission'


class CanGenerateReport(HasFeaturePermission):
    """Permission to generate reports."""
    required_permission = 'can_generate_report'


class CanCreateCases(HasFeaturePermission):
    """Permission to create cases."""
    required_permission = 'can_create_cases'


class CanEditCases(HasFeaturePermission):
    """Permission to edit cases."""
    required_permission = 'can_edit_cases'


class CanDeleteCases(HasFeaturePermission):
    """Permission to delete cases."""
    required_permission = 'can_delete_cases'


class CanManageUsers(HasFeaturePermission):
    """Permission to manage users."""
    required_permission = 'can_manage_users'


class CanViewReports(HasFeaturePermission):
    """Permission to view reports."""
    required_permission = 'can_view_reports'


class CanExportData(HasFeaturePermission):
    """Permission to export data."""
    required_permission = 'can_export_data'


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Object-level permission to only allow owners to edit.
    
    Assumes the model instance has a `created_by` or `user` attribute.
    """
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user is owner of object.
        
        Args:
            request: Django request object
            view: DRF view object
            obj: Model instance
            
        Returns:
            bool: True if user is owner or read-only request
        """
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Superusers and CEOs always have access
        if request.user.is_superuser or getattr(request.user, 'is_ceo', False):
            return True
        
        # Write permissions only to owner
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        elif hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'uploaded_by'):
            return obj.uploaded_by == request.user
        
        return False


class IsSameCompany(permissions.BasePermission):
    """
    Object-level permission to ensure object belongs to user's company.
    
    Assumes the model instance has a `company` attribute.
    """
    message = 'You can only access resources from your own company.'
    
    def has_object_permission(self, request, view, obj):
        """
        Check if object belongs to user's company.
        
        Args:
            request: Django request object
            view: DRF view object
            obj: Model instance
            
        Returns:
            bool: True if object belongs to user's company
        """
        # Superusers and CEOs always have access
        if request.user.is_superuser or getattr(request.user, 'is_ceo', False):
            return True
        
        # Check if object has company attribute
        if not hasattr(obj, 'company'):
            return True  # No company scoping on this object
        
        # Check if user has company_id
        if not hasattr(request, 'company_id') or not request.company_id:
            return False
        
        # Check if object's company matches user's company
        return str(obj.company_id) == str(request.company_id)
