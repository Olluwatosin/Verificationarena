"""
apps/users/serializers.py

Serializers for User authentication and management.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    
    Used for user profile and listing views.
    """
    company_name = serializers.CharField(source='company.name', read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 
            'phone', 'company', 'company_name', 'is_active', 'is_ceo',
            'can_invite_others', 'assigned_region'
        ]
        read_only_fields = ['id', 'company']


class InvitationSerializer(serializers.ModelSerializer):
    """
    Serializer for Invitation model.
    """
    class Meta:
        from .models import Invitation
        model = Invitation
        fields = [
            'id', 'email', 'role_to_assign', 'region_to_assign', 
            'invited_by', 'is_used', 'created_at'
        ]
        read_only_fields = ['id', 'invited_by', 'is_used', 'created_at']


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom JWT token serializer with company information.
    
    Adds company_id to JWT token claims for multi-tenant scoping.
    """
    
    @classmethod
    def get_token(cls, user):
        """
        Generates JWT token with custom claims.
        
        Args:
            user (User): User instance to generate token for
            
        Returns:
            Token: JWT token with company_id claim
        """
        token = super().get_token(user)
        
        # Add custom claims
        token['company_id'] = str(user.company.id) if user.company else None
        token['email'] = user.email
        token['is_ceo'] = user.is_ceo
        
        return token
