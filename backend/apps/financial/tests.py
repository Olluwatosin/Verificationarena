"""Tests for financial services, tasks, and API endpoints."""

from decimal import Decimal
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.cases.models import Case
from apps.companies.models import Company, RequestingOrganization
from apps.financial.models import FinancialSummary, PaymentAuditLog
from apps.financial.services import FinancialService
from apps.financial.tasks import aggregate_financial_data
from apps.permissions.models import UserCompanyPermission
from apps.users.models import User
from apps.verification.models import VerificationType


class FinancialServiceTestCase(TestCase):
    def setUp(self):
        self.company = Company.objects.create(
            name='Acme Corp',
            slug='acme-corp-fin',
            email='ops@acme-fin.test',
            phone='123',
            address='Acme Street',
            is_active=True,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Org A',
            code='ORG-A-FIN',
            email='org-a-fin@test.com',
            phone='123',
            address='Org Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Employment',
            code='EMP-FIN',
            description='Employment verification',
            default_sla_hours=24,
            is_active=True,
        )
        self.actor = User.objects.create_user(
            username='fin_actor',
            email='fin_actor@acme.test',
            password='password123',
            company=self.company,
        )
        self.assignee = User.objects.create_user(
            username='fin_assignee',
            email='fin_assignee@acme.test',
            password='password123',
            company=self.company,
        )
        self.case = Case.objects.create(
            company=self.company,
            case_id='CASE-FIN-1',
            requesting_organization=self.requesting_org,
            verification_type=self.verification_type,
            subject_name='John Doe',
            assigned_to=self.assignee,
        )

    def test_set_and_edit_payment_create_audit_logs(self):
        FinancialService.set_payment_amount(self.case, Decimal('1000.00'), self.actor)
        FinancialService.edit_payment_amount(self.case, Decimal('1200.00'), self.actor)

        reloaded_case = Case.objects.get(id=self.case.id)
        logs = PaymentAuditLog.objects.filter(case=self.case).order_by('timestamp')

        self.assertEqual(reloaded_case.freelancer_payment_amount, Decimal('1200.00'))
        self.assertEqual(reloaded_case.payment_status, 'PENDING')
        self.assertEqual(logs.count(), 2)
        self.assertEqual(logs[0].action, PaymentAuditLog.Action.SET)
        self.assertIsNone(logs[0].old_amount)
        self.assertEqual(logs[0].new_amount, Decimal('1000.00'))
        self.assertEqual(logs[1].action, PaymentAuditLog.Action.EDITED)
        self.assertEqual(logs[1].old_amount, Decimal('1000.00'))
        self.assertEqual(logs[1].new_amount, Decimal('1200.00'))

    @patch('apps.financial.services.NotificationService.send')
    def test_mark_paid_creates_audit_and_triggers_notification(self, mock_send):
        Case.objects.filter(id=self.case.id).update(status=Case.Status.SENT)
        self.case = Case.objects.get(id=self.case.id)
        FinancialService.set_payment_amount(self.case, Decimal('500.00'), self.actor)

        FinancialService.mark_as_paid(self.case, self.actor)

        reloaded_case = Case.objects.get(id=self.case.id)
        log = PaymentAuditLog.objects.filter(
            case=self.case,
            action=PaymentAuditLog.Action.MARKED_PAID,
        ).first()

        self.assertEqual(reloaded_case.payment_status, 'PAID')
        self.assertEqual(reloaded_case.status, Case.Status.PAID)
        self.assertIsNotNone(reloaded_case.paid_at)
        self.assertIsNotNone(log)
        self.assertEqual(log.new_amount, Decimal('500.00'))
        payment_calls = [
            call
            for call in mock_send.call_args_list
            if call.kwargs.get('notification_type') == 'payment_marked_paid'
        ]
        self.assertEqual(len(payment_calls), 1)


class AggregateFinancialDataTaskTestCase(TestCase):
    def setUp(self):
        self.company_a = Company.objects.create(
            name='Alpha Ltd',
            slug='alpha-ltd-fin',
            email='alpha-fin@test.com',
            phone='111',
            address='Alpha Street',
            is_active=True,
        )
        self.company_b = Company.objects.create(
            name='Beta Ltd',
            slug='beta-ltd-fin',
            email='beta-fin@test.com',
            phone='222',
            address='Beta Street',
            is_active=True,
        )
        self.requesting_org_a = RequestingOrganization.objects.create(
            company=self.company_a,
            name='Org A',
            code='ORG-A-TASK',
            email='org-a-task@test.com',
            phone='111',
            address='Alpha Street',
            is_active=True,
        )
        self.requesting_org_b = RequestingOrganization.objects.create(
            company=self.company_b,
            name='Org B',
            code='ORG-B-TASK',
            email='org-b-task@test.com',
            phone='222',
            address='Beta Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Identity',
            code='ID-FIN',
            description='Identity check',
            default_sla_hours=24,
            is_active=True,
        )

    def _create_paid_case(self, company, requesting_org, case_id, amount, paid_at):
        case = Case.objects.create(
            company=company,
            case_id=case_id,
            requesting_organization=requesting_org,
            verification_type=self.verification_type,
            subject_name='Paid User',
            freelancer_payment_amount=amount,
            payment_status='PAID',
            paid_at=paid_at,
        )
        Case.objects.filter(id=case.id).update(status=Case.Status.PAID)
        return case

    def test_aggregate_financial_data_creates_monthly_company_summaries(self):
        now = timezone.now()
        previous_month = (now.replace(day=1) - timezone.timedelta(days=1)).replace(day=15)

        self._create_paid_case(
            company=self.company_a,
            requesting_org=self.requesting_org_a,
            case_id='CASE-A-1',
            amount=Decimal('100.00'),
            paid_at=now,
        )
        self._create_paid_case(
            company=self.company_a,
            requesting_org=self.requesting_org_a,
            case_id='CASE-A-2',
            amount=Decimal('50.00'),
            paid_at=now,
        )
        self._create_paid_case(
            company=self.company_b,
            requesting_org=self.requesting_org_b,
            case_id='CASE-B-1',
            amount=Decimal('200.00'),
            paid_at=now,
        )
        self._create_paid_case(
            company=self.company_a,
            requesting_org=self.requesting_org_a,
            case_id='CASE-A-OLD',
            amount=Decimal('999.00'),
            paid_at=previous_month,
        )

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


class FinancialExportApiTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.company = Company.objects.create(
            name='Gamma Ltd',
            slug='gamma-ltd-fin',
            email='gamma-fin@test.com',
            phone='333',
            address='Gamma Street',
            is_active=True,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Org C',
            code='ORG-C-API',
            email='org-c-api@test.com',
            phone='333',
            address='Gamma Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Education',
            code='EDU-FIN',
            description='Education check',
            default_sla_hours=24,
            is_active=True,
        )
        self.user = User.objects.create_user(
            username='fin_api_user',
            email='fin_api_user@gamma.test',
            password='password123',
            company=self.company,
        )
        UserCompanyPermission.objects.create(
            user=self.user,
            company=self.company,
            role='MANAGER',
            can_view_financial=True,
            can_export_financial=True,
            is_active=True,
        )
        Case.objects.create(
            company=self.company,
            case_id='CASE-CSV-1',
            requesting_organization=self.requesting_org,
            verification_type=self.verification_type,
            subject_name='CSV User',
            freelancer_payment_amount=Decimal('700.00'),
            payment_status='PAID',
            paid_at=timezone.now(),
        )

    def _authenticate(self):
        token_response = self.client.post(
            '/api/v1/auth/token/',
            {'username': 'fin_api_user', 'password': 'password123'},
            format='json',
        )
        self.assertEqual(token_response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")

    def test_export_csv_returns_company_scoped_download(self):
        self._authenticate()
        response = self.client.get('/api/v1/financial/export/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('attachment; filename="financial_export.csv"', response['Content-Disposition'])

        body = response.content.decode('utf-8')
        self.assertIn('case_id,freelancer,amount,status,paid_date,company', body)
        self.assertIn('CASE-CSV-1', body)
        self.assertIn('700.00', body)
