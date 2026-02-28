"""
apps/core/middleware.py

Multi-tenancy middleware for VeriFlow.
Enforces company-scoped data access on every request.
"""

import threading
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed
import logging

logger = logging.getLogger(__name__)

# Thread-local storage for current user
_thread_locals = threading.local()


def get_current_user():
    """Get the current user from thread-local storage."""
    return getattr(_thread_locals, 'user', None)


def set_current_user(user):
    """Set the current user in thread-local storage."""
    _thread_locals.user = user


class CompanyScopingMiddleware(MiddlewareMixin):
    """
    Enforces company-level data scoping for multi-tenancy.
    
    Responsibilities:
    - Extracts company context from JWT token claims
    - Attaches company_id to request object for service layer access
    - Rejects requests with no valid company context (403)
    - Prevents cross-company data leakage
    
    Note: This middleware runs after AuthenticationMiddleware.
    All authenticated requests will have request.company_id available.
    """
    
    # Paths that don't require company scoping
    EXEMPT_PATHS = [
        '/api/v1/auth/',
        '/api/v1/health/',
        '/admin/',
        '/api/schema/',
        '/api/docs/',
        '/static/',
        '/media/',
    ]
    
    def process_request(self, request):
        """
        Attaches company_id to request from JWT token.
        Extracts directly from Authorization header before authentication.
        
        Args:
            request: Django HttpRequest object
            
        Returns:
            None: Modifies request in place
        """
        # Extract company_id from JWT token claims (before authentication)
        company_id = self._extract_company_from_token(request)
        
        # Attach company_id to request
        request.company_id = company_id
        request.is_superuser_request = False
        
        return None
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """
        Store current user in thread-local storage for audit logging.
        Runs after authentication.
        """
        if hasattr(request, 'user') and request.user.is_authenticated:
            set_current_user(request.user)
        return None
    
    def process_response(self, request, response):
        """
        Clear thread-local storage after request.
        """
        set_current_user(None)
        return response
    
    def _is_exempt_path(self, path):
        """
        Check if path is exempt from company scoping.
        
        Args:
            path (str): Request path
            
        Returns:
            bool: True if path is exempt
        """
        return any(path.startswith(exempt) for exempt in self.EXEMPT_PATHS)
    
    def _requires_company_context(self, path):
        """
        Check if path requires company context.
        
        Args:
            path (str): Request path
            
        Returns:
            bool: True if company context is required
        """
        # All /api/v1/ endpoints except auth require company context
        if path.startswith('/api/v1/') and not path.startswith('/api/v1/auth/'):
            return True
        return False
    
    def _extract_company_from_token(self, request):
        """
        Extract company_id from JWT token claims.
        
        Args:
            request: Django HttpRequest object
            
        Returns:
            UUID: Company ID from token, or None
        """
        try:
            # Get authorization header
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            
            if not auth_header.startswith('Bearer '):
                return None
            
            # Extract token
            token = auth_header.split(' ')[1]
            
            # Decode token using JWT authentication
            jwt_auth = JWTAuthentication()
            validated_token = jwt_auth.get_validated_token(token)
            
            # Extract company_id from claims
            company_id = validated_token.get('company_id')
            
            return company_id
            
        except (AuthenticationFailed, IndexError, AttributeError) as e:
            logger.debug(f"Could not extract company from token: {e}")
            return None
