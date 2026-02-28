"""Filter definitions for financial APIs."""

import django_filters

from apps.financial.models import PaymentAuditLog


class PaymentAuditLogFilter(django_filters.FilterSet):
    """Filterset for payment audit log list endpoint."""

    case = django_filters.UUIDFilter(field_name='case_id')
    changed_by = django_filters.UUIDFilter(field_name='changed_by_id')
    action = django_filters.CharFilter(field_name='action')
    timestamp = django_filters.DateFromToRangeFilter(field_name='timestamp')
    company = django_filters.UUIDFilter(field_name='company_id')

    class Meta:
        model = PaymentAuditLog
        fields = ['case', 'changed_by', 'action', 'timestamp', 'company']
