"""Task-level tests for case workflows."""

from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from apps.cases.models import Case
from apps.cases.tasks import check_sla_deadlines
from apps.companies.models import Company, RequestingOrganization
from apps.verification.models import VerificationType


class CheckSlaDeadlinesTaskTestCase(TestCase):
    """Tests for SLA deadline Celery task."""

    def setUp(self):
        self.company = Company.objects.create(
            name='Acme Corp',
            slug='acme-corp',
            email='ops@acme.test',
            phone='123',
            address='Acme Street',
            is_active=True,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Org A',
            code='ORG-A',
            email='org-a@test.com',
            phone='123',
            address='Org Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Employment',
            code='EMP',
            description='Employment verification',
            default_sla_hours=24,
            is_active=True,
        )

    @patch('apps.cases.tasks.sla.send_sla_breach_notification.delay')
    def test_check_sla_deadlines_marks_overdue_and_enqueues_notification(self, mock_delay):
        overdue_case = Case.objects.create(
            company=self.company,
            case_id='CASE-OVERDUE-1',
            requesting_organization=self.requesting_org,
            verification_type=self.verification_type,
            subject_name='John Overdue',
            sla_deadline=timezone.now() - timezone.timedelta(hours=2),
            is_overdue=False,
            priority='MEDIUM',
        )
        Case.objects.create(
            company=self.company,
            case_id='CASE-FUTURE-1',
            requesting_organization=self.requesting_org,
            verification_type=self.verification_type,
            subject_name='Jane Future',
            sla_deadline=timezone.now() + timezone.timedelta(hours=2),
            is_overdue=False,
            priority='MEDIUM',
        )

        result = check_sla_deadlines()

        updated_overdue_case = Case.objects.get(id=overdue_case.id)
        self.assertTrue(updated_overdue_case.is_overdue)
        self.assertEqual(result['overdue_count'], 1)
        mock_delay.assert_called_once_with([str(overdue_case.id)])
