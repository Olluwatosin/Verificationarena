"""
apps/permissions/models.py

Permission models for role-based access control.
"""

from django.db import models
from simple_history.models import HistoricalRecords
from apps.core.models import TimeStampedModel
from apps.audit.services import AuditService


class UserCompanyPermission(TimeStampedModel):
    """
    User permissions within a specific company context.

    Tenant-scoped: Defines what a user can do within their company.
    """

    FEATURE_FLAG_FIELDS = (
        'can_view_financial',
        'can_set_payment',
        'can_mark_paid',
        'can_export_financial',
        'can_create_case',
        'can_claim_case',
        'can_assign_case',
        'can_approve_submission',
        'can_complete_case',
        'can_deliver_case',
        'can_reopen_case',
        'can_generate_report',
        'can_view_documents',
        'can_upload_documents',
        'can_manage_users',
        'can_manage_permissions',
        'can_view_audit',
    )
    TRACKED_FIELDS = ('role', *FEATURE_FLAG_FIELDS, 'is_active')
    OVERRIDE_ROLES = ('CEO',)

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
            ('CEO', 'Chief Executive Officer'),
            ('ADMIN', 'Administrator'),
            ('MANAGER', 'Manager'),
            ('AGENT', 'Agent'),
            ('VIEWER', 'Viewer'),
            ('FREELANCER', 'Freelancer Agent'),
            ('OPERATIONS', 'Operations Manager'),
        ]
    )

    # Feature flags - Financial permissions
    can_view_financial = models.BooleanField(default=False)
    can_set_payment = models.BooleanField(default=False)
    can_mark_paid = models.BooleanField(default=False)
    can_export_financial = models.BooleanField(default=False)

    # Feature flags - Case permissions
    can_create_case = models.BooleanField(default=False)
    can_claim_case = models.BooleanField(default=False)
    can_assign_case = models.BooleanField(default=False)
    can_approve_submission = models.BooleanField(default=False)
    can_complete_case = models.BooleanField(default=False)
    can_deliver_case = models.BooleanField(default=False)
    can_reopen_case = models.BooleanField(default=False)

    # Feature flags - Report permissions
    can_generate_report = models.BooleanField(default=False)

    # Feature flags - Document permissions
    can_view_documents = models.BooleanField(default=False)
    can_upload_documents = models.BooleanField(default=False)

    # Feature flags - System permissions
    can_manage_users = models.BooleanField(default=False)
    can_manage_permissions = models.BooleanField(default=False)
    can_view_audit = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)
    is_ceo = models.BooleanField(default=False, help_text='Designates that this user is a CEO within this company context.')
    history = HistoricalRecords()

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

    @classmethod
    def get_active_for_request(cls, request):
        """
        Fetch request user's active permission record in request company scope.

        Args:
            request: Django request object

        Returns:
            UserCompanyPermission | None: Permission object or None if not found/scoped.
        """
        if not request.user or not request.user.is_authenticated:
            return None
        if not hasattr(request, 'company_id') or not request.company_id:
            return None

        return cls.objects.filter(
            user=request.user,
            company_id=request.company_id,
            is_active=True,
        ).first()

    def has_permission(self, permission_name):
        """
        Check if user has a specific permission.
        CEO role bypasses all feature flag checks.
        """
        if not self.is_active:
            return False
        if self.role in self.OVERRIDE_ROLES:
            return True
        if permission_name not in self.FEATURE_FLAG_FIELDS:
            return False

        return bool(getattr(self, permission_name, False))

    def _snapshot(self):
        """Return tracked fields used for change detection."""
        return {field: getattr(self, field) for field in self.TRACKED_FIELDS}

    def _build_change_description(self, changes):
        """Build human-readable change summary for AuditLog."""
        return '; '.join(
            f"{field}: {vals['old']} -> {vals['new']}"
            for field, vals in changes.items()
        )

    def _write_audit_log(self, action, old_value, new_value, description):
        """Write permission change to AuditLog."""
        from apps.core.middleware import get_current_user

        actor = get_current_user() or self.user

        AuditService.log(
            company=self.company,
            actor=actor,
            action=f'permission_{action.lower()}',
            target_type='Permission',
            target_id=self.pk,
            metadata={
                'old': old_value,
                'new': new_value,
                'description': description,
                'source': 'apps.permissions.models.UserCompanyPermission',
            },
        )

    def _send_permission_changed_notification(self, description):
        """Notify affected user that their permissions changed."""
        try:
            from apps.notifications.models import NotificationLog
            from apps.notifications.services import NotificationService

            NotificationService.send(
                notification_type=NotificationLog.NotificationType.PERMISSION_CHANGED,
                recipient=self.user,
                context={
                    'title': 'Your permissions were updated',
                    'message': description,
                    'role': self.role,
                    'is_active': self.is_active,
                },
            )
        except Exception:
            # Notification failures should not block permission persistence.
            return

    def save(self, *args, **kwargs):
        """Override save to log all permission changes to AuditLog."""
        is_create = self._state.adding
        old_state = None

        if not is_create:
            existing = UserCompanyPermission.objects.filter(pk=self.pk).first()
            if existing:
                old_state = existing._snapshot()

        super().save(*args, **kwargs)

        new_state = self._snapshot()
        if is_create:
            self._write_audit_log(
                action='CREATE',
                old_value=None,
                new_value=new_state,
                description='Created permission profile',
            )
            self._send_permission_changed_notification('Your permission profile was created.')
            return

        if old_state is None or old_state == new_state:
            return

        changes = {
            field: {'old': old_state[field], 'new': new_state[field]}
            for field in self.TRACKED_FIELDS
            if old_state[field] != new_state[field]
        }
        self._write_audit_log(
            action='UPDATE',
            old_value={field: vals['old'] for field, vals in changes.items()},
            new_value={field: vals['new'] for field, vals in changes.items()},
            description=self._build_change_description(changes),
        )
        self._send_permission_changed_notification(
            f"Your permissions changed: {self._build_change_description(changes)}"
        )

    def delete(self, *args, **kwargs):
        """Override delete to log permission deletion to AuditLog."""
        old_state = self._snapshot()
        self._send_permission_changed_notification('Your permission profile was removed.')
        self._write_audit_log(
            action='DELETE',
            old_value=old_state,
            new_value=None,
            description='Deleted permission profile',
        )
        super().delete(*args, **kwargs)
