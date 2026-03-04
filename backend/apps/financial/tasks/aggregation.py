"""apps/financial/tasks/aggregation.py

Financial aggregation tasks.
"""

from decimal import Decimal

from celery import shared_task
from django.db.models import Count, Sum
from django.utils import timezone

from apps.cases.models import Case
from apps.financial.models import FinancialSummary


@shared_task(name='apps.financial.tasks.aggregate_financial_data')
def aggregate_financial_data():
    """
    Precompute per-company monthly financial summaries.

    Returns:
        dict: Aggregation counters.
    """
    now = timezone.now()
    year = now.year
    month = now.month

    monthly_cases = Case.objects.filter(
        is_deleted=False,
        payment_status='PAID',
        paid_at__year=year,
        paid_at__month=month,
    )

    grouped = monthly_cases.values('company_id').annotate(
        transaction_count=Count('id'),
        total_amount=Sum('freelancer_payment_amount'),
    )

    processed = 0
    for row in grouped:
        FinancialSummary.objects.update_or_create(
            company_id=row['company_id'],
            year=year,
            month=month,
            defaults={
                'transaction_count': row['transaction_count'] or 0,
                'total_amount': row['total_amount'] or Decimal('0.00'),
            },
        )
        processed += 1

    return {
        'year': year,
        'month': month,
        'companies_processed': processed,
    }
