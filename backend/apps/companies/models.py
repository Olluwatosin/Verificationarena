"""
apps/companies/models.py

Company model for multi-tenant architecture.
Every tenant-specific data model must reference this via ForeignKey.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class Company(TimeStampedModel):
    """
    Represents a company/tenant in the VeriFlow system.
    
    Responsibilities:
    - Acts as the root entity for multi-tenancy
    - All tenant-scoped models must have a ForeignKey to Company
    - Enforces data isolation between companies
    """
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Indexed for fast lookups by slug during authentication
    class Meta:
        verbose_name_plural = 'Companies'
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name
