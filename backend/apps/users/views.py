"""
apps/users/views.py

Views for user authentication and management.
"""

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, CustomTokenObtainPairSerializer

User = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom JWT token view with company information.
    
    Returns JWT tokens with company_id embedded in claims.
    """
    serializer_class = CustomTokenObtainPairSerializer


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for User model.
    
    Provides read-only access to user information.
    Users can only view users within their own company.
    """
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Returns user queryset scoped to authenticated user's company.
        
        Returns:
            QuerySet: Filtered User queryset
        """
        if self.request.user.is_superuser:
            return User.objects.all()
        return User.objects.filter(company_id=self.request.company_id)
