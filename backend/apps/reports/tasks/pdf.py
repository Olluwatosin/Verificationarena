"""apps/reports/tasks/pdf.py

Long-running PDF report generation tasks.
"""

from celery import shared_task

from apps.audit.services import AuditService


@shared_task(name='apps.reports.tasks.generate_pdf_report')
def generate_pdf_report(report_request_id):
    """
    Placeholder PDF generation task routed to slow reports queue.

    Args:
        report_request_id (str): Identifier for report request.

    Returns:
        dict: Task metadata.
    """
    AuditService.log(
        company=None,
        actor=None,
        action='report_generated',
        target_type='Report',
        target_id=report_request_id,
        metadata={
            'status': 'queued',
            'source': 'apps.reports.tasks.generate_pdf_report',
        },
    )
    return {
        'report_request_id': str(report_request_id),
        'status': 'queued',
    }
