"""
apps/core/permissions.py

Custom permission classes for VeriFlow.
Enforces company-scoped access and role-based permissions.
"""

from rest_framework import permissions
from apps.permissions.models import UserCompanyPermission
import logging

logger = logging.getLogger(__name__)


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
        
        # Superusers always have access
        if request.user.is_superuser:
            logger.debug(f"IsCompanyMember: Superuser access granted")
            return True
        
        # Check if user has company_id
        has_company = hasattr(request, 'company_id') and request.company_id is not None
        logger.debug(f"IsCompanyMember: user={request.user.email}, has_company_id={has_company}, company_id={getattr(request, 'company_id', 'NOT_SET')}")
        return has_company


class HasCompanyPermission(permissions.BasePermission):
    """
    Permission to check specific company permissions.
    
    Usage in views:
        permission_classes = [HasCompanyPermission]
        required_permission = 'can_create_cases'
    """
    message = 'You do not have permission to perform this action.'
    
    def has_permission(self, request, view):
        """
        Check if user has required company permission.
        
        Args:
            request: Django request object
            view: DRF view object
            
        Returns:
            bool: True if user has required permission
        """
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superusers always have access
        if request.user.is_superuser:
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
            user_permission = UserCompanyPermission.objects.get(
                user=request.user,
                company_id=request.company_id,
                is_active=True
            )
            
            # Check if user has the required permission
            return getattr(user_permission, required_permission, False)
            
        except UserCompanyPermission.DoesNotExist:
            return False


class CanCreateCases(HasCompanyPermission):
    """Permission to create cases."""
    required_permission = 'can_create_cases'


class CanEditCases(HasCompanyPermission):
    """Permission to edit cases."""
    required_permission = 'can_edit_cases'


class CanDeleteCases(HasCompanyPermission):
    """Permission to delete cases."""
    required_permission = 'can_delete_cases'


class CanAssignCases(HasCompanyPermission):
    """Permission to assign cases."""
    required_permission = 'can_assign_cases'


class CanViewFinancial(HasCompanyPermission):
    """Permission to view financial data."""
    required_permission = 'can_view_financial'


class CanManageUsers(HasCompanyPermission):
    """Permission to manage users."""
    required_permission = 'can_manage_users'


class CanViewReports(HasCompanyPermission):
    """Permission to view reports."""
    required_permission = 'can_view_reports'


class CanExportData(HasCompanyPermission):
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
        
        # Superusers always have access
        if request.user.is_superuser:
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
        # Superusers always have access
        if request.user.is_superuser:
            return True
        
        # Check if object has company attribute
        if not hasattr(obj, 'company'):
            return True  # No company scoping on this object
        
        # Check if user has company_id
        if not hasattr(request, 'company_id') or not request.company_id:
            return False
        
        # Check if object's company matches user's company
        return str(obj.company_id) == str(request.company_id)
