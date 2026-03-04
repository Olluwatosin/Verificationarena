"""
apps/companies/team_models.py

Team model for organizing users within companies.
"""

from django.db import models
from apps.core.models import TimeStampedModel


class Team(TimeStampedModel):
    """
    Teams within a company for organizing case assignments.
    
    Tenant-scoped: Each team belongs to a company.
    """
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='teams'
    )
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name_plural = 'Teams'
        unique_together = [['company', 'code']]
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['company', 'code']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.company.name})"
