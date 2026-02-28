"""apps/reports/tasks/__init__.py

Report generation Celery tasks.
"""

from .pdf import generate_pdf_report

__all__ = ('generate_pdf_report',)
