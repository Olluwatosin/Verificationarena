"""apps/reports/tasks/pdf.py

Long-running PDF report generation tasks.
"""

from __future__ import annotations

from pathlib import Path

from celery import shared_task
from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone

from apps.audit.services import AuditService
from apps.documents.models import Document
from apps.notifications.models import NotificationLog
from apps.notifications.services import NotificationService
from apps.reports.models import ReportRequest


def _verification_result(case):
    """
    Compute human-readable verification result string from case status.
    """
    if case.status in [case.Status.COMPLETED, case.Status.PAID]:
        return 'Verified'
    if case.status in [case.Status.PENDING_ADMIN_APPROVAL]:
        return 'Approved'
    return 'Pending'


def _template_environment():
    """
    Build Jinja2 environment for report template rendering.
    """
    from jinja2 import Environment, FileSystemLoader, select_autoescape

    templates_dir = Path(settings.BASE_DIR) / 'templates' / 'reports'
    return Environment(
        loader=FileSystemLoader(str(templates_dir)),
        autoescape=select_autoescape(['html', 'xml']),
    )


@shared_task(name='apps.reports.tasks.generate_pdf_report')
def generate_pdf_report(report_request_id):
    """
    Generate PDF report from case and submission data.

    Args:
        report_request_id (str): Identifier for `ReportRequest`.

    Returns:
        dict: Report generation outcome metadata.
    """
    report_request = (
        ReportRequest.objects.select_related(
            'case',
            'company',
            'requested_by',
            'case__verification_type',
            'case__requesting_organization',
        )
        .prefetch_related('case__submissions__issuing_authority', 'case__documents')
        .filter(id=report_request_id)
        .first()
    )
    if not report_request:
        return {'status': 'skipped', 'reason': 'report_request_not_found'}

    report_request.status = ReportRequest.Status.PROCESSING
    report_request.error_message = ''
    report_request.save(update_fields=['status', 'error_message', 'updated_at'])

    case = report_request.case
    AuditService.log(
        company=report_request.company,
        actor=None,
        action='report_generation_started',
        target_type='Report',
        target_id=report_request_id,
        metadata={
            'case_id': case.case_id,
            'source': 'apps.reports.tasks.generate_pdf_report',
        },
    )

    try:
        env = _template_environment()
        template_candidates = [
            f"{case.verification_type.code.lower()}.html",
            f"{case.verification_type.name.lower().replace(' ', '_')}.html",
            'default.html',
        ]
        template = None
        chosen_template_name = None
        for candidate in template_candidates:
            try:
                template = env.get_template(candidate)
                chosen_template_name = candidate
                break
            except Exception:
                continue
        if template is None:
            raise ValueError('No report template found, including default.html.')

        latest_submission = case.submissions.order_by('-submission_date').first()
        issuing_authority = None
        if latest_submission and latest_submission.issuing_authority:
            issuing_authority = latest_submission.issuing_authority.name

        evidence_documents = [
            {
                'file_name': doc.file_name,
                'link': doc.file.url,
                'file_type': doc.file_type,
            }
            for doc in case.documents.filter(is_deleted=False).exclude(document_type='report')
        ]

        rendered_html = template.render(
            case=case,
            company=report_request.company,
            verification_type=case.verification_type,
            latest_submission=latest_submission,
            subject={
                'name': case.subject_name,
                'email': case.subject_email,
                'phone': case.subject_phone,
            },
            issuing_authority=issuing_authority or 'N/A',
            verification_result=_verification_result(case),
            evidence_list=evidence_documents,
            generated_date=timezone.now(),
            case_reference=case.case_id,
        )

        from weasyprint import HTML

        pdf_bytes = HTML(string=rendered_html, base_url=str(settings.BASE_DIR)).write_pdf()
        timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
        filename = f"report_{case.case_id}_{timestamp}.pdf"
        content = ContentFile(pdf_bytes, name=filename)

        output_document = Document.objects.create(
            company=report_request.company,
            case=case,
            uploaded_by=report_request.requested_by,
            file=content,
            file_name=filename,
            file_size=len(pdf_bytes),
            file_type='application/pdf',
            document_type='report',
            description=f'Generated via template {chosen_template_name}',
        )

        generated_at = timezone.now()
        report_request.status = ReportRequest.Status.COMPLETED
        report_request.output_document = output_document
        report_request.generated_at = generated_at
        report_request.save(update_fields=['status', 'output_document', 'generated_at', 'updated_at'])

        if report_request.requested_by:
            NotificationService.send(
                notification_type=NotificationLog.NotificationType.REPORT_READY,
                recipient=report_request.requested_by,
                context={
                    'title': f'Report ready: {case.case_id}',
                    'message': f'Report for case {case.case_id} is ready for download.',
                    'case_id': case.case_id,
                    'report_request_id': str(report_request.id),
                    'document_id': str(output_document.id),
                },
            )

        AuditService.log(
            company=report_request.company,
            actor=None,
            action='report_generated',
            target_type='Report',
            target_id=report_request.id,
            metadata={
                'case_id': case.case_id,
                'document_id': str(output_document.id),
                'source': 'apps.reports.tasks.generate_pdf_report',
            },
        )
        return {
            'report_request_id': str(report_request.id),
            'status': 'completed',
            'document_id': str(output_document.id),
        }
    except Exception as exc:
        report_request.status = ReportRequest.Status.FAILED
        report_request.error_message = str(exc)
        report_request.save(update_fields=['status', 'error_message', 'updated_at'])
        AuditService.log(
            company=report_request.company,
            actor=None,
            action='report_generation_failed',
            target_type='Report',
            target_id=report_request.id,
            metadata={
                'case_id': case.case_id,
                'error': str(exc),
                'source': 'apps.reports.tasks.generate_pdf_report',
            },
        )
        return {
            'report_request_id': str(report_request.id),
            'status': 'failed',
            'error': str(exc),
        }
