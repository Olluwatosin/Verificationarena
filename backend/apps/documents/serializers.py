"""
apps/documents/serializers.py

Serializers for document upload and retrieval APIs in the Documents app.
"""

from typing import Any

from django.shortcuts import get_object_or_404
from rest_framework import serializers

from apps.cases.models import Case
from apps.documents.models import Document
from apps.documents.validators import validate_document_file


class DocumentSerializer(serializers.ModelSerializer):
    """
    Read serializer for document records.

    Exposes metadata used by the frontend to render document lists and actions.
    """

    case_id = serializers.CharField(source='case.case_id', read_only=True)
    uploaded_by_email = serializers.EmailField(source='uploaded_by.email', read_only=True)

    class Meta:
        model = Document
        fields = [
            'id',
            'company',
            'case',
            'case_id',
            'uploaded_by',
            'uploaded_by_email',
            'file_name',
            'file_size',
            'file_type',
            'document_type',
            'description',
            'is_verified',
            'verified_at',
            'verified_by',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class DocumentCreateSerializer(serializers.Serializer):
    """
    Input serializer for secure document uploads.

    Validates:
    - Company-scoped case ownership
    - File size limits
    - Server-side binary signature for allowed MIME types
    """

    case_id = serializers.UUIDField()
    document_type = serializers.ChoiceField(
        choices=[
            'client_doc',
            'evidence',
            'signed_confirmation',
            'report',
        ]
    )
    description = serializers.CharField(required=False, allow_blank=True)
    file = serializers.FileField()

    def validate_case_id(self, value):
        """
        Ensure target case belongs to the request company scope.

        Args:
            value (Any): Case UUID from request payload.

        Returns:
            Any: Unchanged UUID value when valid.

        Raises:
            serializers.ValidationError: If case does not belong to current company scope.
        """
        request = self.context['request']
        case = get_object_or_404(
            Case.objects.filter(is_deleted=False),
            id=value,
            company_id=request.company_id,
        )
        self.context['case'] = case
        return value

    def validate_file(self, value):
        """
        Validate uploaded file size and content signature.

        Args:
            value (Any): Uploaded file object.

        Returns:
            Any: Uploaded file object when valid.

        Raises:
            serializers.ValidationError: If file does not satisfy allowed constraints.
        """
        normalized_mime = validate_document_file(value)
        self.context['normalized_mime_type'] = normalized_mime
        return value

    def create(self, validated_data):
        """
        Create a company-scoped document from validated upload payload.

        Args:
            validated_data (dict[str, Any]): Validated serializer data.

        Returns:
            Document: Newly created document instance.

        Raises:
            KeyError: If expected request/case context was not provided.
        """
        request = self.context['request']
        case = self.context['case']
        uploaded_file = validated_data['file']
        file_type = self.context.get('normalized_mime_type', uploaded_file.content_type or 'application/octet-stream')

        return Document.objects.create(
            company_id=request.company_id,
            case=case,
            uploaded_by=request.user,
            file=uploaded_file,
            file_name=uploaded_file.name,
            file_size=uploaded_file.size,
            file_type=file_type,
            document_type=validated_data['document_type'],
            description=validated_data.get('description', ''),
        )
