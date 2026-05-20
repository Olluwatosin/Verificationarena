"""
apps/core/middleware.py

Multi-tenancy middleware for VeriFlow.
Enforces company-scoped data access on every request.
"""

import threading
from django.utils.deprecation import MiddlewareMixin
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
    - Implements CEO Override for cross-company visibility
    - Rejects requests with no valid company context (where applicable)
    
    Note: This middleware runs on every request.
    Authenticated requests will have request.company_id available.
    """
    
    def process_request(self, request):
        """
        Extracts company context and attaches to request.
        
        Logic:
        1. If user is CEO (is_ceo=True), company_id is None (cross-company access).
        2. Otherwise, extracts company_id from JWT token claims.
        
        Args:
            request: Django HttpRequest object
            
        Returns:
            None: Modifies request in place
        """
        request.company_id = None
        request.is_ceo = False
        
        try:
            # Attempt to get user and token info from JWT
            jwt_auth = JWTAuthentication()
            header = jwt_auth.get_header(request)
            
            if header:
                raw_token = jwt_auth.get_raw_token(header)
                validated_token = jwt_auth.get_validated_token(raw_token)
                user = jwt_auth.get_user(validated_token)
                
                if user:
                    # CEO Override logic
                    if getattr(user, 'is_ceo', False):
                        request.company_id = None
                        request.is_ceo = True
                        logger.debug(f"CEO Override active for user: {user.email}")
                    else:
                        # Standard company scoping
                        request.company_id = validated_token.get('company_id')
                        request.is_ceo = False
                        logger.debug(f"Company scoping active: {request.company_id} for user: {user.email}")
        
        except (AuthenticationFailed, Exception) as e:
            # Fallback for unauthenticated requests or invalid tokens
            # Scoping will be enforced by permission classes
            logger.debug(f"CompanyScopingMiddleware: Could not determine company context: {e}")
            pass
            
        return None
    
    def process_view(self, request, view_func, view_args, view_kwargs):
        """
        Store current user in thread-local storage for audit logging.
        Runs after Django's AuthenticationMiddleware.
        """
        if hasattr(request, 'user') and request.user.is_authenticated:
            set_current_user(request.user)
            
            # Sync is_ceo from user if not set (important for tests using force_authenticate)
            if not getattr(request, 'is_ceo', False):
                request.is_ceo = getattr(request.user, 'is_ceo', False)
            
            # Sync company_id from user if not set
            if not getattr(request, 'company_id', None):
                request.company_id = getattr(request.user, 'company_id', None)
                
        return None
    
    def process_response(self, request, response):
        """
        Clear thread-local storage after request.
        """
        set_current_user(None)
        return response
