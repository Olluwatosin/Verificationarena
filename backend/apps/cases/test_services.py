"""Tests for case service layer."""

from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.cases.models import Case
from apps.cases.services import CaseService
from apps.companies.models import Company, RequestingOrganization
from apps.users.models import User
from apps.verification.models import VerificationType


class CaseServiceTestCase(TestCase):
    """Case service tests for creation, assignment, transitions, and SLA metrics."""

    def setUp(self):
        self.company = Company.objects.create(
            name='Case Corp',
            slug='case-corp',
            email='ops@case.test',
            phone='123',
            address='Case Street',
            is_active=True,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Requester',
            code='REQ-1',
            email='requester@test.com',
            phone='111',
            address='Requester Address',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Education',
            code='EDU',
            description='Education verification',
            default_sla_hours=72,
            sla_days=5,
            is_active=True,
        )
        self.actor = User.objects.create_user(
            username='actor',
            email='actor@test.com',
            password='password123',
            company=self.company,
        )
        self.assignee = User.objects.create_user(
            username='assignee',
            email='assignee@test.com',
            password='password123',
            company=self.company,
        )

    def _case_data(self, case_id='CASE-100'):
        return {
            'case_id': case_id,
            'requesting_organization': self.requesting_org,
            'verification_type': self.verification_type,
            'subject_name': 'John Doe',
            'subject_email': 'john@example.com',
            'subject_phone': '123456789',
            'priority': 'MEDIUM',
            'notes': '',
        }

    def test_create_auto_calculates_sla_deadline(self):
        case = CaseService.create(self._case_data(), self.company)
        self.assertEqual(case.status, Case.Status.NEW)
        expected_date = (timezone.now() + timezone.timedelta(days=5)).date()
        self.assertEqual(case.sla_deadline.date(), expected_date)

    @patch('apps.cases.services.NotificationService.send')
    def test_assign_updates_status_and_audits(self, mock_send):
        case = CaseService.create(self._case_data('CASE-101'), self.company)
        CaseService.transition(case=case, new_status=Case.Status.READY_FOR_ASSIGNMENT, actor=self.actor)
        CaseService.assign(case=case, assignee=self.assignee, actor=self.actor)
        case = Case.objects.get(id=case.id)

        self.assertEqual(case.status, Case.Status.ASSIGNED)
        self.assertEqual(case.assigned_to_id, self.assignee.id)
        self.assertTrue(
            AuditLog.objects.filter(
                target_type='Case',
                target_id=case.id,
                action='case_assigned',
            ).exists()
        )
        mock_send.assert_called_once()

    @patch('apps.cases.services.NotificationService.send')
    def test_transition_validates_state_machine(self, mock_send):
        case = CaseService.create(self._case_data('CASE-102'), self.company)
        with self.assertRaises(ValueError):
            CaseService.transition(
                case=case,
                new_status=Case.Status.PENDING_ADMIN_APPROVAL,
                actor=self.actor,
            )

        CaseService.transition(case=case, new_status=Case.Status.READY_FOR_ASSIGNMENT, actor=self.actor)
        CaseService.assign(case=case, assignee=self.assignee, actor=self.actor)
        CaseService.transition(case=case, new_status=Case.Status.IN_PROGRESS, actor=self.actor)
        CaseService.transition(
            case=case,
            new_status=Case.Status.PENDING_OPERATION_APPROVAL,
            actor=self.actor,
        )
        CaseService.transition(
            case=case,
            new_status=Case.Status.PENDING_ADMIN_APPROVAL,
            actor=self.actor,
        )
        CaseService.transition(case=case, new_status=Case.Status.COMPLETED, actor=self.actor)
        case = Case.objects.get(id=case.id)
        self.assertEqual(case.status, Case.Status.COMPLETED)
        self.assertGreaterEqual(mock_send.call_count, 5)

    def test_sla_compliance_calculation(self):
        on_time = CaseService.create(self._case_data('CASE-103'), self.company)
        late = CaseService.create(self._case_data('CASE-104'), self.company)

        now = timezone.now()
        Case.objects.filter(id=on_time.id).update(
            status=Case.Status.COMPLETED,
            completed_at=now,
            sla_deadline=now + timezone.timedelta(hours=1),
        )
        Case.objects.filter(id=late.id).update(
            status=Case.Status.COMPLETED,
            completed_at=now + timezone.timedelta(hours=2),
            sla_deadline=now,
        )

        compliance = CaseService.calculate_sla_compliance(company=self.company)
        self.assertEqual(compliance, 50.0)
