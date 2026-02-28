"""
apps/permissions/decorators.py

Permission decorators for function-based views.
"""

from functools import wraps

from django.http import JsonResponse

from apps.permissions.models import UserCompanyPermission


def _permission_denied(message, status=403):
    return JsonResponse({'error': message}, status=status)


def _has_company_scope(request):
    return hasattr(request, 'company_id') and bool(request.company_id)


def _get_user_permission(request):
    if not request.user.is_authenticated:
        return None
    if not _has_company_scope(request):
        return None
    return UserCompanyPermission.get_active_for_request(request)


def require_permission(permission_name):
    """Decorator to check if user has a specific dynamic permission."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return _permission_denied('Authentication required', 401)
            if not _has_company_scope(request):
                return _permission_denied('Company scope is required', 403)

            user_perm = _get_user_permission(request)
            if not user_perm:
                return _permission_denied('No permissions found for this company', 403)

            if not user_perm.has_permission(permission_name):
                return _permission_denied(f'Permission denied: {permission_name} required', 403)

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def require_any_permission(*permission_names):
    """Decorator to check if user has any of the specified permissions."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return _permission_denied('Authentication required', 401)
            if not _has_company_scope(request):
                return _permission_denied('Company scope is required', 403)

            user_perm = _get_user_permission(request)
            if not user_perm:
                return _permission_denied('No permissions found for this company', 403)

            if not any(user_perm.has_permission(name) for name in permission_names):
                return _permission_denied(
                    f'Permission denied: one of {permission_names} required',
                    403,
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def require_all_permissions(*permission_names):
    """Decorator to check if user has all of the specified permissions."""

    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return _permission_denied('Authentication required', 401)
            if not _has_company_scope(request):
                return _permission_denied('Company scope is required', 403)

            user_perm = _get_user_permission(request)
            if not user_perm:
                return _permission_denied('No permissions found for this company', 403)

            if not all(user_perm.has_permission(name) for name in permission_names):
                return _permission_denied(
                    f'Permission denied: all of {permission_names} required',
                    403,
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
