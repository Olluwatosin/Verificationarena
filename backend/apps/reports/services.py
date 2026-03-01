"""
apps/reports/services.py

Service layer for report generation requests and download orchestration.
"""

from __future__ import annotations

from django.shortcuts import get_object_or_404

from apps.audit.services import AuditService
from apps.cases.models import Case
from apps.reports.models import ReportRequest
from apps.reports.tasks import generate_pdf_report


class ReportService:
    """
    Encapsulates report generation request/lookup business logic.
    """

    @staticmethod
    def queue_generation(case_id, company_id, actor):
        """
        Create report request row and enqueue generation task.

        Args:
            case_id: Case UUID.
            company_id: Request company UUID scope.
            actor: Requesting user.

        Returns:
            ReportRequest: Newly created report request.
        """
        case = get_object_or_404(
            Case.objects.filter(is_deleted=False),
            id=case_id,
            company_id=company_id,
        )
        report_request = ReportRequest.objects.create(
            company_id=company_id,
            case=case,
            requested_by=actor,
            status=ReportRequest.Status.PENDING,
        )
        generate_pdf_report.delay(str(report_request.id))
        AuditService.log(
            company=case.company,
            actor=actor,
            action='report_generation_requested',
            target_type='Report',
            target_id=report_request.id,
            metadata={
                'case_id': case.case_id,
                'source': 'apps.reports.services.ReportService.queue_generation',
            },
        )
        return report_request

    @staticmethod
    def latest_completed_report(case_id, company_id):
        """
        Retrieve latest completed report request for case in company scope.

        Args:
            case_id: Case UUID.
            company_id: Company UUID scope.

        Returns:
            ReportRequest | None: Most recent completed report request.
        """
        return (
            ReportRequest.objects.filter(
                case_id=case_id,
                company_id=company_id,
                status=ReportRequest.Status.COMPLETED,
                output_document__isnull=False,
            )
            .select_related('output_document', 'case', 'company')
            .order_by('-generated_at', '-created_at')
            .first()
        )
