"""
apps/users/views.py

Views for user authentication and management with security features.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from .serializers import UserSerializer, CustomTokenObtainPairSerializer
from apps.core.permissions import IsCompanyMember

User = get_user_model()


@method_decorator(ratelimit(key='ip', rate='5/m', method='POST'), name='post')
class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom JWT token view with company information and rate limiting.
    
    Returns JWT tokens with company_id embedded in claims.
    Rate limited to 5 attempts per minute per IP.
    """
    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        """
        Handle token generation with rate limiting.
        
        Args:
            request: Django request object
            *args: Additional arguments
            **kwargs: Additional keyword arguments
            
        Returns:
            Response: JWT tokens or error
        """
        try:
            response = super().post(request, *args, **kwargs)
            return response
        except Exception as e:
            return Response(
                {'error': 'Authentication failed', 'detail': str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )


@method_decorator(ratelimit(key='ip', rate='10/m', method='POST'), name='post')
class CustomTokenRefreshView(TokenRefreshView):
    """
    Custom token refresh view with rate limiting.
    
    Rate limited to 10 attempts per minute per IP.
    """
    permission_classes = [AllowAny]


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
        
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return User.objects.none()
        
        return User.objects.filter(
            company_id=self.request.company_id,
            is_active=True
        )
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """
        Get current user's profile.
        
        Args:
            request: Django request object
            
        Returns:
            Response: Current user data
        """
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @method_decorator(ratelimit(key='user', rate='3/h', method='POST'))
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """
        Change user password with rate limiting.
        
        Rate limited to 3 attempts per hour per user.
        
        Args:
            request: Django request object
            
        Returns:
            Response: Success or error message
        """
        user = request.user
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not old_password or not new_password:
            return Response(
                {'error': 'Both old_password and new_password are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not user.check_password(old_password):
            return Response(
                {'error': 'Old password is incorrect'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(new_password)
        user.save()
        
        return Response({'message': 'Password changed successfully'})
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """
        Logout user by blacklisting refresh token.
        
        Args:
            request: Django request object
            
        Returns:
            Response: Success message
        """
        try:
            refresh_token = request.data.get('refresh') or request.data.get('refresh_token')
            if not refresh_token:
                return Response(
                    {'error': 'Refresh token is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            token = RefreshToken(refresh_token)
            token.blacklist()
            
            return Response({'message': 'Logout successful'})
        except (TokenError, InvalidToken) as e:
            return Response(
                {'error': 'Invalid token', 'detail': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
