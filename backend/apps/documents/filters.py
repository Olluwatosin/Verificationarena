"""
apps/documents/filters.py

Filter definitions for document list endpoint.
"""

import django_filters

from apps.documents.models import Document


class DocumentFilter(django_filters.FilterSet):
    """
    Filtering options for company-scoped document retrieval.
    """

    case = django_filters.UUIDFilter(field_name='case_id')
    document_type = django_filters.CharFilter(field_name='document_type')
    uploaded_by = django_filters.UUIDFilter(field_name='uploaded_by_id')
    created_at = django_filters.DateFromToRangeFilter(field_name='created_at')

    class Meta:
        model = Document
        fields = ['case', 'document_type', 'uploaded_by', 'created_at']
