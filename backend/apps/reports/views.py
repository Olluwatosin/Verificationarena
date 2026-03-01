"""
apps/reports/views.py

API endpoints for asynchronous report generation and secure downloads.
"""

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.documents.services import DocumentAccessService
from apps.permissions.permissions import CanGenerateReport
from apps.audit.services import AuditService
from apps.reports.models import ReportRequest
from apps.reports.serializers import ReportRequestSerializer
from apps.reports.services import ReportService


class ReportViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Report endpoints for generation and download by case.
    """

    serializer_class = ReportRequestSerializer
    permission_classes = [IsAuthenticated, CanGenerateReport]

    def get_queryset(self):
        """
        Return report requests within request company scope.
        """
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return ReportRequest.objects.none()
        return ReportRequest.objects.filter(company_id=self.request.company_id).select_related(
            'company', 'case', 'requested_by', 'output_document'
        ).order_by('-created_at')

    @action(detail=False, methods=['post'], url_path='(?P<case_id>[^/.]+)/generate')
    def generate(self, request, case_id=None):
        """
        Queue async report generation for a company-scoped case.
        """
        report_request = ReportService.queue_generation(
            case_id=case_id,
            company_id=request.company_id,
            actor=request.user,
        )
        return Response(
            {
                'message': 'Report generation queued',
                'report_request': ReportRequestSerializer(report_request).data,
            },
            status=status.HTTP_202_ACCEPTED,
        )

    @action(detail=False, methods=['get'], url_path='(?P<case_id>[^/.]+)/download')
    def download(self, request, case_id=None):
        """
        Return signed download URL for latest completed case report.
        """
        latest = ReportService.latest_completed_report(case_id=case_id, company_id=request.company_id)
        if not latest:
            return Response(
                {'detail': 'No completed report available for this case yet.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        document = latest.output_document
        download_url = DocumentAccessService.generate_download_url(document=document, request=request)
        AuditService.log(
            company=latest.company,
            actor=request.user,
            action='report_download_url_requested',
            target_type='Report',
            target_id=latest.id,
            metadata={
                'case_id': latest.case.case_id,
                'document_id': str(document.id),
                'source': 'apps.reports.views.ReportViewSet.download',
            },
        )
        return Response(
            {
                'case_id': latest.case.case_id,
                'report_request_id': str(latest.id),
                'document_id': str(document.id),
                'url': download_url,
            },
            status=status.HTTP_200_OK,
        )
