"""Filter definitions for case API."""

import django_filters

from apps.cases.models import Case


class CaseFilter(django_filters.FilterSet):
    """Case list filterset."""

    status = django_filters.CharFilter(field_name='status')
    verification_type = django_filters.UUIDFilter(field_name='verification_type_id')
    assignee = django_filters.UUIDFilter(field_name='assigned_to_id')
    sla_deadline = django_filters.DateFromToRangeFilter(field_name='sla_deadline')
    company = django_filters.UUIDFilter(field_name='company_id')
    created_at = django_filters.DateFromToRangeFilter(field_name='created_at')

    class Meta:
        model = Case
        fields = [
            'status',
            'verification_type',
            'assignee',
            'sla_deadline',
            'company',
            'created_at',
        ]
