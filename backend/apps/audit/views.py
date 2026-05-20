"""
apps/audit/views.py

Read-only API views for company-scoped audit logs.
"""

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from apps.audit.models import AuditLog
from apps.audit.serializers import AuditLogSerializer
from apps.permissions.permissions import CanViewAudit


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only audit log listing endpoint.
    """

    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated, CanViewAudit]
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Return company-scoped immutable audit entries.
        """
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return AuditLog.objects.none()

        return AuditLog.objects.filter(company_id=self.request.company_id).select_related(
            'company', 'actor'
        ).order_by('-created_at')
