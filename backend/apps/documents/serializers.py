"""
apps/documents/serializers.py

Serializers for document upload and retrieval APIs in the Documents app.
"""

from typing import Any

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers

from apps.cases.models import Case
from apps.documents.models import Document
from apps.documents.validators import validate_document_file
from apps.documents.utils import ImageOptimizer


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
            'metadata',
            'is_verified',
            'verified_at',
            'verified_by',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'company',
            'case',
            'case_id',
            'uploaded_by',
            'uploaded_by_email',
            'file_name',
            'file_size',
            'file_type',
            'metadata',
            'verified_at',
            'verified_by',
            'created_at',
            'updated_at',
        ]

    def validate_is_verified(self, value):
        """
        Ensure is_verified can only be changed by Admin or CEO.
        """
        request = self.context.get('request')
        if not request:
            return value

        # If it's not being changed, return early
        if self.instance and self.instance.is_verified == value:
            return value

        # Use permissions from request or role
        user = request.user
        from apps.permissions.models import UserCompanyPermission
        user_perm = UserCompanyPermission.get_active_for_request(request)
        
        is_ceo = getattr(user, 'is_ceo', False)
        is_admin = user_perm and user_perm.role == 'ADMIN'

        if not (is_ceo or is_admin):
            raise serializers.ValidationError("Only Admins and CEOs can verify documents.")

        return value

    def update(self, instance, validated_data):
        """
        Handle document updates with verification logging.
        """
        request = self.context.get('request')
        is_verified = validated_data.get('is_verified')
        
        if is_verified is not None and is_verified != instance.is_verified:
            if is_verified:
                instance.verified_at = timezone.now()
                instance.verified_by = request.user if request else None
            else:
                instance.verified_at = None
                instance.verified_by = None
                
        return super().update(instance, validated_data)


class DocumentCreateSerializer(serializers.Serializer):
    """
    Input serializer for secure document uploads with Image Optimization.

    Validates:
    - Company-scoped case ownership
    - File size limits
    - Server-side binary signature for allowed MIME types
    - Role-based upload permissions (Freelancer check)
    """

    case_id = serializers.UUIDField()
    document_type = serializers.ChoiceField(
        choices=Document.DocumentType.choices
    )
    description = serializers.CharField(required=False, allow_blank=True)
    file = serializers.FileField()

    def validate_case_id(self, value):
        """
        Ensure target case belongs to the request company scope.
        Freelancers can only upload to cases assigned to them.
        """
        request = self.context['request']
        user = request.user
        
        from apps.permissions.models import UserCompanyPermission
        user_perm = UserCompanyPermission.get_active_for_request(request)
        
        is_ceo = getattr(user, 'is_ceo', False)
        
        # Base filter: company scope
        query = Case.objects.filter(is_deleted=False)
        if not is_ceo:
            query = query.filter(company_id=request.company_id)
        
        # Freelancer restriction
        if user_perm and user_perm.role == 'FREELANCER':
            query = query.filter(assigned_to=user)

        case = get_object_or_404(query, id=value)
        self.context['case'] = case
        return value

    def validate_file(self, value):
        """
        Validate uploaded file size and content signature.
        """
        normalized_mime = validate_document_file(value)
        self.context['normalized_mime_type'] = normalized_mime
        return value

    def create(self, validated_data):
        """
        Create a company-scoped document with image optimization.
        """
        request = self.context['request']
        case = self.context['case']
        uploaded_file = validated_data['file']
        
        # Image Optimization
        optimized_file, metadata, file_type = ImageOptimizer.optimize(uploaded_file)

        return Document.objects.create(
            company_id=case.company_id, # Use case company to handle CEO cross-company uploads correctly
            case=case,
            uploaded_by=request.user,
            file=optimized_file,
            file_name=optimized_file.name,
            file_size=optimized_file.size,
            file_type=file_type,
            document_type=validated_data['document_type'],
            description=validated_data.get('description', ''),
            metadata=metadata,
        )
