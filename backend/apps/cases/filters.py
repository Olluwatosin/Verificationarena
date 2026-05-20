"""Filter definitions for case API."""

import django_filters

from apps.cases.models import Case


class CaseFilter(django_filters.FilterSet):
    """Case list filterset."""

    status = django_filters.CharFilter(field_name='status')
    verification_type = django_filters.UUIDFilter(field_name='verification_type_id')
    assignee = django_filters.UUIDFilter(field_name='assigned_to_id')
    team = django_filters.UUIDFilter(field_name='team_id')
    claimed_by = django_filters.UUIDFilter(field_name='claimed_by_id')
    verification_mode = django_filters.CharFilter(field_name='verification_mode')
    sla_deadline = django_filters.DateFromToRangeFilter(field_name='sla_deadline')
    company = django_filters.UUIDFilter(field_name='company_id')
    created_at = django_filters.DateFromToRangeFilter(field_name='created_at')
    country = django_filters.CharFilter(field_name='country')

    class Meta:
        model = Case
        fields = [
            'status',
            'verification_type',
            'assignee',
            'team',
            'claimed_by',
            'verification_mode',
            'sla_deadline',
            'company',
            'created_at',
            'country',
        ]
