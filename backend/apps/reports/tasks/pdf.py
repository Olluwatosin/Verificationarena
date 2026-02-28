"""apps/reports/tasks/pdf.py

Long-running PDF report generation tasks.
"""

from celery import shared_task


@shared_task(name='apps.reports.tasks.generate_pdf_report')
def generate_pdf_report(report_request_id):
    """
    Placeholder PDF generation task routed to slow reports queue.

    Args:
        report_request_id (str): Identifier for report request.

    Returns:
        dict: Task metadata.
    """
    return {
        'report_request_id': str(report_request_id),
        'status': 'queued',
    }
