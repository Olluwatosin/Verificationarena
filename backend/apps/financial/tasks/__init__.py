"""apps/financial/tasks/__init__.py

Financial Celery tasks.
"""

from .aggregation import aggregate_financial_data

__all__ = ('aggregate_financial_data',)
