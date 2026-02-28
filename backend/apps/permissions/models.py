"""
apps/permissions/models.py

Permission models for role-based access control.
"""

from django.db import models
from django.contrib.auth import get_user_model
from apps.core.models import TimeStampedModel


class UserCompanyPermission(TimeStampedModel):
    """
    User permissions within a specific company context.
    
    Tenant-scoped: Defines what a user can do within their company.
    """
    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='company_permissions'
    )
    company = models.ForeignKey(
        'companies.Company',
        on_delete=models.CASCADE,
        related_name='user_permissions'
    )
    role = models.CharField(
        max_length=50,
        choices=[
            ('ADMIN', 'Administrator'),
            ('MANAGER', 'Manager'),
            ('AGENT', 'Agent'),
            ('VIEWER', 'Viewer'),
        ]
    )
    
    # Granular permissions
    can_create_cases = models.BooleanField(default=False)
    can_edit_cases = models.BooleanField(default=False)
    can_delete_cases = models.BooleanField(default=False)
    can_assign_cases = models.BooleanField(default=False)
    can_view_financial = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    can_view_reports = models.BooleanField(default=False)
    can_export_data = models.BooleanField(default=False)
    
    is_active = models.BooleanField(default=True)
    
    # Indexed for fast permission checks
    class Meta:
        verbose_name_plural = 'User Company Permissions'
        unique_together = [['user', 'company']]
        indexes = [
            models.Index(fields=['user', 'company']),
            models.Index(fields=['company', 'role']),
            models.Index(fields=['company', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.role} @ {self.company.name}"
