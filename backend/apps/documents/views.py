"""
apps/documents/views.py

API views for company-scoped document upload and secure retrieval.
"""

from django.conf import settings
from django.http import FileResponse
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.documents.filters import DocumentFilter
from apps.documents.models import Document
from apps.documents.serializers import DocumentCreateSerializer, DocumentSerializer
from apps.documents.services import DocumentAccessService


class DocumentViewSet(viewsets.ModelViewSet):
    """
    CRUD endpoints for documents with strict company scoping.
    """

    permission_classes = [IsAuthenticated]
    filterset_class = DocumentFilter

    def get_queryset(self):
        """
        Return current company-scoped non-deleted documents.

        Returns:
            QuerySet[Document]: Filtered document queryset for request company.
        """
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return Document.objects.none()

        return Document.objects.filter(
            company_id=self.request.company_id,
            is_deleted=False,
        ).select_related('company', 'case', 'uploaded_by', 'verified_by').order_by('-created_at')

    def get_serializer_class(self):
        """
        Resolve serializer class by action.

        Returns:
            type: Serializer class used for current action.
        """
        if self.action == 'create':
            return DocumentCreateSerializer
        return DocumentSerializer

    def create(self, request, *args, **kwargs):
        """
        Upload a new document with server-side file validation.

        Args:
            request: DRF request with multipart payload.

        Returns:
            Response: Created document payload.
        """
        serializer = self.get_serializer(data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        document = serializer.save()
        output = DocumentSerializer(document, context=self.get_serializer_context())
        return Response(output.data, status=status.HTTP_201_CREATED)

    def perform_destroy(self, instance):
        """
        Soft-delete a document instead of hard-delete.

        Args:
            instance (Document): Target document.
        """
        from django.utils import timezone

        instance.is_deleted = True
        instance.deleted_at = timezone.now()
        instance.save(update_fields=['is_deleted', 'deleted_at', 'updated_at'])

    @action(detail=True, methods=['get'], url_path='download-url')
    def download_url(self, request, pk=None):
        """
        Generate secure temporary download URL for a document.

        Returns:
            Response: URL payload with expiration metadata.
        """
        document = self.get_object()
        url = DocumentAccessService.generate_download_url(document=document, request=request)
        return Response(
            {
                'document_id': str(document.id),
                'url': url,
                'expires_in_seconds': int(settings.DOCUMENT_SIGNED_URL_TTL_SECONDS),
            },
            status=status.HTTP_200_OK,
        )


class SecureDocumentDownloadView(APIView):
    """
    Validates local signed token and serves the document stream.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Download a file using a signed short-lived token.

        Args:
            request: DRF request containing `token` query parameter.

        Returns:
            FileResponse: Streamed file response when token and scope are valid.
        """
        token = request.query_params.get('token')
        if not token:
            return Response({'detail': 'Missing token.'}, status=status.HTTP_400_BAD_REQUEST)

        document = DocumentAccessService.resolve_local_token(token=token, request=request)
        file_handle = document.file.open('rb')
        response = FileResponse(
            file_handle,
            as_attachment=True,
            filename=document.file_name,
            content_type=document.file_type,
        )
        return response
