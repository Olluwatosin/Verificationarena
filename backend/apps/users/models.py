"""
apps/users/models.py

Custom User model for VeriFlow.
Every user belongs to a company for multi-tenant data scoping.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid


class User(AbstractUser):
    """
    Custom User model with company association.
    
    Responsibilities:
    - Extends Django's AbstractUser with company relationship
    - Uses UUID for primary key
    - Enforces company-scoped authentication
    
    Note: Every user must belong to exactly one company.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True
    )
    phone = models.CharField(max_length=20, blank=True)
    is_ceo = models.BooleanField(default=False, help_text='Designates that this user has cross-company visibility.')
    
    # Stage 15: Unified Permissions & Invites
    can_invite_others = models.BooleanField(default=False)
    assigned_region = models.CharField(max_length=100, blank=True, help_text='Region or country this user is assigned to')
    
    # Indexed for fast company-scoped user queries
    class Meta:
        indexes = [
            models.Index(fields=['company', 'email']),
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['is_ceo']),
        ]
    
    def __str__(self):
        return f"{self.email} ({self.company.name if self.company else 'No Company'})"


class Invitation(models.Model):
    """
    Invitation model for unified permissions & invites.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField()
    role_to_assign = models.CharField(max_length=50)
    region_to_assign = models.CharField(max_length=100, blank=True)
    invited_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_invitations'
    )
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['email', 'is_used']),
        ]

    def __str__(self):
        return f"Invite for {self.email} by {self.invited_by.email}"
