"""
apps/verification/models.py

Verification types and issuing authorities for VeriFlow.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class VerificationType(TimeStampedModel):
    """
    Types of verifications that can be performed.
    
    Examples: Employment, Education, Criminal Record, Reference Check
    Global data - not tenant-scoped.
    """
    name = models.CharField(max_length=255, unique=True)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    default_sla_hours = models.IntegerField(
        default=72,
        help_text="Default SLA in hours for this verification type"
    )
    sla_days = models.PositiveIntegerField(
        default=3,
        help_text="Default SLA in days for this verification type"
    )
    is_active = models.BooleanField(default=True)
    
    # Indexed for fast lookups
    class Meta:
        verbose_name_plural = 'Verification Types'
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name


class IssuingAuthority(TimeStampedModel):
    """
    Authorities that issue documents/credentials being verified.
    
    Examples: Universities, Government Agencies, Previous Employers
    Global data - not tenant-scoped.
    """
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    authority_type = models.CharField(
        max_length=50,
        choices=[
            ('EDUCATIONAL', 'Educational Institution'),
            ('GOVERNMENT', 'Government Agency'),
            ('EMPLOYER', 'Employer'),
            ('PROFESSIONAL', 'Professional Body'),
            ('OTHER', 'Other'),
        ]
    )
    country = models.CharField(max_length=100)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Indexed for fast lookups
    class Meta:
        verbose_name_plural = 'Issuing Authorities'
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['authority_type']),
            models.Index(fields=['country']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.country})"
