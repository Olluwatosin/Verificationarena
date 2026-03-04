"""
apps/companies/models.py

Company and RequestingOrganization models for multi-tenant architecture.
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


class RequestingOrganization(TimeStampedModel):
    """
    Organizations that request verification services.
    
    Tenant-scoped: Each company has its own set of requesting organizations.
    """
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='requesting_organizations'
    )
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50)
    contact_person = models.CharField(max_length=255, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Indexed for fast company-scoped queries
    class Meta:
        verbose_name_plural = 'Requesting Organizations'
        unique_together = [['company', 'code']]
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['company', 'code']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.company.name})"


from apps.companies.team_models import Team

__all__ = ['Company', 'RequestingOrganization', 'Team']
