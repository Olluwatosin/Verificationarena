"""Task-level tests for financial workflows."""

from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from apps.companies.models import Company
from apps.financial.models import FinancialSummary, PaymentAuditLog
from apps.financial.tasks import aggregate_financial_data


class AggregateFinancialDataTaskTestCase(TestCase):
    """Tests for financial aggregation Celery task."""

    def setUp(self):
        self.company_a = Company.objects.create(
            name='Alpha Ltd',
            slug='alpha-ltd',
            email='alpha@test.com',
            phone='111',
            address='Alpha Street',
            is_active=True,
        )
        self.company_b = Company.objects.create(
            name='Beta Ltd',
            slug='beta-ltd',
            email='beta@test.com',
            phone='222',
            address='Beta Street',
            is_active=True,
        )

    def test_aggregate_financial_data_creates_monthly_company_summaries(self):
        now = timezone.now()

        log_a1 = PaymentAuditLog.objects.create(
            company=self.company_a,
            transaction_id='TX-A-1',
            transaction_type='PAYMENT',
            amount=Decimal('100.00'),
            currency='USD',
            payment_method='CARD',
            status='COMPLETED',
        )
        log_a2 = PaymentAuditLog.objects.create(
            company=self.company_a,
            transaction_id='TX-A-2',
            transaction_type='PAYMENT',
            amount=Decimal('50.00'),
            currency='USD',
            payment_method='CARD',
            status='COMPLETED',
        )
        PaymentAuditLog.objects.create(
            company=self.company_b,
            transaction_id='TX-B-1',
            transaction_type='PAYMENT',
            amount=Decimal('200.00'),
            currency='USD',
            payment_method='BANK_TRANSFER',
            status='COMPLETED',
        )
        old_log = PaymentAuditLog.objects.create(
            company=self.company_a,
            transaction_id='TX-A-OLD',
            transaction_type='PAYMENT',
            amount=Decimal('999.00'),
            currency='USD',
            payment_method='CARD',
            status='COMPLETED',
        )

        previous_month = (now.replace(day=1) - timezone.timedelta(days=1)).replace(day=15)
        PaymentAuditLog.objects.filter(id=old_log.id).update(created_at=previous_month)

        result = aggregate_financial_data()

        summary_a = FinancialSummary.objects.get(company=self.company_a, year=now.year, month=now.month)
        summary_b = FinancialSummary.objects.get(company=self.company_b, year=now.year, month=now.month)

        self.assertEqual(result['companies_processed'], 2)
        self.assertEqual(summary_a.transaction_count, 2)
        self.assertEqual(summary_a.total_amount, Decimal('150.00'))
        self.assertEqual(summary_b.transaction_count, 1)
        self.assertEqual(summary_b.total_amount, Decimal('200.00'))
        self.assertFalse(
            FinancialSummary.objects.filter(
                company=self.company_a,
                year=previous_month.year,
                month=previous_month.month,
            ).exists()
        )

