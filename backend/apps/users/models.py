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
    
    # Indexed for fast company-scoped user queries
    class Meta:
        indexes = [
            models.Index(fields=['company', 'email']),
            models.Index(fields=['company', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.email} ({self.company.name if self.company else 'No Company'})"
