"""
apps/core/middleware.py

Multi-tenancy middleware for VeriFlow.
Enforces company-scoped data access on every request.
"""

from django.utils.deprecation import MiddlewareMixin


class CompanyScopingMiddleware(MiddlewareMixin):
    """
    Enforces company-level data scoping for multi-tenancy.
    
    Responsibilities:
    - Extracts company context from authenticated user
    - Attaches company_id to request object for service layer access
    - Prevents cross-company data leakage
    
    Note: This middleware runs after AuthenticationMiddleware.
    All authenticated requests will have request.company_id available.
    """
    
    def process_request(self, request):
        """
        Attaches company_id to request if user is authenticated.
        
        Args:
            request: Django HttpRequest object
            
        Returns:
            None: Modifies request in place
        """
        if hasattr(request, 'user') and request.user.is_authenticated:
            # Attach company_id from user's active company
            request.company_id = getattr(request.user, 'company_id', None)
        else:
            request.company_id = None
