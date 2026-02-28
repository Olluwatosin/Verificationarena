"""
apps/audit/tests.py

Tests for immutable audit logging and AuditService integration behavior.
"""

from django.test import TestCase

from apps.audit.models import AuditLog
from apps.audit.services import AuditService
from apps.cases.services import CaseService
from apps.companies.models import Company, RequestingOrganization
from apps.notifications.models import NotificationLog
from apps.notifications.tasks.delivery import send_notification
from apps.users.models import User
from apps.verification.models import VerificationType


class AuditLogModelTestCase(TestCase):
    """
    Verifies immutability constraints on AuditLog entries.
    """

    def setUp(self):
        self.company = Company.objects.create(
            name='Audit Corp',
            slug='audit-corp',
            email='audit@test.com',
            phone='111',
            address='Audit Street',
            is_active=True,
        )
        self.user = User.objects.create_user(
            username='audit_user',
            email='audit_user@test.com',
            password='password123',
            company=self.company,
        )

    def test_audit_log_cannot_be_updated_or_deleted(self):
        entry = AuditService.log(
            company=self.company,
            actor=self.user,
            action='test_action',
            target_type='Case',
            target_id='CASE-ABC',
            metadata={'source': 'test'},
        )

        entry.action = 'mutated_action'
        with self.assertRaises(ValueError):
            entry.save()

        with self.assertRaises(ValueError):
            entry.delete()

    def test_audit_service_normalizes_non_uuid_target_id(self):
        entry = AuditService.log(
            company=self.company,
            actor=self.user,
            action='test_action',
            target_type='Case',
            target_id='LEGACY-STRING-ID',
            metadata={},
        )
        self.assertIsNotNone(entry.target_id)


class AuditFlowIntegrationTestCase(TestCase):
    """
    Verifies required audit events across business/system flows.
    """

    def setUp(self):
        self.company = Company.objects.create(
            name='Flow Corp',
            slug='flow-corp',
            email='flow@test.com',
            phone='123',
            address='Flow Street',
            is_active=True,
        )
        self.user = User.objects.create_user(
            username='flow_user',
            email='flow_user@test.com',
            password='password123',
            company=self.company,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Flow Org',
            code='FLOW-ORG',
            email='org@test.com',
            phone='123',
            address='Org Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Flow Verification',
            code='FLOW',
            description='Flow verification',
            default_sla_hours=24,
            sla_days=2,
            is_active=True,
        )

    def test_case_creation_logs_business_audit_entry(self):
        case = CaseService.create(
            {
                'case_id': 'FLOW-CASE-1',
                'requesting_organization': self.requesting_org,
                'verification_type': self.verification_type,
                'subject_name': 'Flow Subject',
                'subject_email': 'flow.subject@test.com',
                'subject_phone': '123',
                'priority': 'MEDIUM',
                'notes': '',
            },
            self.company,
            actor=self.user,
        )
        self.assertTrue(
            AuditLog.objects.filter(
                action='case_created',
                target_type='Case',
                target_id=case.id,
                actor=self.user,
            ).exists()
        )

    def test_notification_dispatch_logs_system_audit_entry(self):
        send_notification(
            notification_type=NotificationLog.NotificationType.CASE_ASSIGNED,
            recipient_id=str(self.user.id),
            company_id=str(self.company.id),
            context={'title': 'Case Assigned', 'message': 'A new case was assigned.'},
        )

        self.assertTrue(
            AuditLog.objects.filter(
                action='notification_dispatched',
                target_type='Notification',
                actor__isnull=True,
            ).exists()
        )
