"""
apps/reports/serializers.py

Serializers for report request generation/download APIs.
"""

from rest_framework import serializers

from apps.reports.models import ReportRequest


class ReportRequestSerializer(serializers.ModelSerializer):
    """
    Read serializer for report generation request records.
    """

    case_id = serializers.CharField(source='case.case_id', read_only=True)
    document_id = serializers.UUIDField(source='output_document.id', read_only=True)

    class Meta:
        model = ReportRequest
        fields = [
            'id',
            'company',
            'case',
            'case_id',
            'requested_by',
            'status',
            'document_id',
            'generated_at',
            'error_message',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields
