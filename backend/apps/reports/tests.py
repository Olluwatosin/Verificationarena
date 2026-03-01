"""
apps/reports/tests.py

Tests for report generation request/download endpoints and PDF task execution.
"""

import types
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from apps.audit.models import AuditLog
from apps.cases.models import Case
from apps.companies.models import Company, RequestingOrganization
from apps.documents.models import Document
from apps.permissions.models import UserCompanyPermission
from apps.reports.models import ReportRequest
from apps.reports.tasks import generate_pdf_report
from apps.users.models import User
from apps.verification.models import VerificationType


class ReportApiTestCase(TestCase):
    """
    Validates report generation queueing and secure download retrieval.
    """

    def setUp(self):
        self.client = APIClient()
        self.company = Company.objects.create(
            name='Reports Corp',
            slug='reports-corp',
            email='reports@test.com',
            phone='111',
            address='Reports Street',
            is_active=True,
        )
        self.user = User.objects.create_user(
            username='reports_user',
            email='reports_user@test.com',
            password='password123',
            company=self.company,
        )
        UserCompanyPermission.objects.create(
            user=self.user,
            company=self.company,
            role='MANAGER',
            can_generate_report=True,
            is_active=True,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Reports Org',
            code='REP-ORG',
            email='rep-org@test.com',
            phone='111',
            address='Org Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Employment',
            code='EMP-REP',
            description='Employment verification',
            default_sla_hours=24,
            is_active=True,
        )
        self.case = Case.objects.create(
            company=self.company,
            case_id='REP-CASE-1',
            requesting_organization=self.requesting_org,
            verification_type=self.verification_type,
            subject_name='Report Subject',
        )

    def _authenticate(self):
        token_response = self.client.post(
            '/api/v1/auth/token/',
            {'username': 'reports_user', 'password': 'password123'},
            format='json',
        )
        self.assertEqual(token_response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")

    @patch('apps.reports.services.generate_pdf_report.delay')
    def test_generate_endpoint_queues_report_and_logs_audit(self, mock_delay):
        self._authenticate()
        response = self.client.post(f'/api/v1/reports/{self.case.id}/generate/')
        self.assertEqual(response.status_code, 202)

        request_row = ReportRequest.objects.get(case=self.case)
        self.assertEqual(request_row.status, ReportRequest.Status.PENDING)
        mock_delay.assert_called_once_with(str(request_row.id))
        self.assertTrue(
            AuditLog.objects.filter(
                action='report_generation_requested',
                target_type='Report',
                target_id=request_row.id,
            ).exists()
        )

    def test_download_endpoint_returns_signed_url_for_completed_report(self):
        self._authenticate()
        report_file = SimpleUploadedFile(
            'report.pdf',
            b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF',
            content_type='application/pdf',
        )
        document = Document.objects.create(
            company=self.company,
            case=self.case,
            uploaded_by=self.user,
            file=report_file,
            file_name='report.pdf',
            file_size=report_file.size,
            file_type='application/pdf',
            document_type='report',
        )
        ReportRequest.objects.create(
            company=self.company,
            case=self.case,
            requested_by=self.user,
            status=ReportRequest.Status.COMPLETED,
            output_document=document,
        )

        response = self.client.get(f'/api/v1/reports/{self.case.id}/download/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('url', response.data)
        self.assertIn('/api/v1/documents/secure-download/', response.data['url'])


class ReportTaskTestCase(TestCase):
    """
    Validates asynchronous report task completion flow with mocked WeasyPrint.
    """

    def setUp(self):
        self.company = Company.objects.create(
            name='Task Reports Corp',
            slug='task-reports-corp',
            email='task-reports@test.com',
            phone='222',
            address='Task Street',
            is_active=True,
        )
        self.user = User.objects.create_user(
            username='task_reports_user',
            email='task_reports_user@test.com',
            password='password123',
            company=self.company,
        )
        self.requesting_org = RequestingOrganization.objects.create(
            company=self.company,
            name='Task Reports Org',
            code='TASK-REP-ORG',
            email='task-rep-org@test.com',
            phone='222',
            address='Task Org Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Education',
            code='EDU-REP',
            description='Education verification',
            default_sla_hours=24,
            is_active=True,
        )
        self.case = Case.objects.create(
            company=self.company,
            case_id='REP-CASE-TASK',
            requesting_organization=self.requesting_org,
            verification_type=self.verification_type,
            subject_name='Task Subject',
        )

    @patch('apps.reports.tasks.pdf.NotificationService.send')
    def test_generate_pdf_task_marks_request_completed_and_creates_document(self, mock_notify):
        request_row = ReportRequest.objects.create(
            company=self.company,
            case=self.case,
            requested_by=self.user,
            status=ReportRequest.Status.PENDING,
        )

        class _FakeTemplate:
            def render(self, **kwargs):
                return '<html><body>Report</body></html>'

        class _FakeEnvironment:
            def get_template(self, name):
                return _FakeTemplate()

        class _FakeHTML:
            def __init__(self, string=None, base_url=None):
                self.string = string
                self.base_url = base_url

            def write_pdf(self):
                return b'%PDF-1.4 fake report bytes'

        fake_weasyprint = types.SimpleNamespace(HTML=_FakeHTML)
        with patch('apps.reports.tasks.pdf._template_environment', return_value=_FakeEnvironment()):
            with patch.dict('sys.modules', {'weasyprint': fake_weasyprint}):
                result = generate_pdf_report(str(request_row.id))

        request_row.refresh_from_db()
        self.assertEqual(request_row.status, ReportRequest.Status.COMPLETED)
        self.assertIsNotNone(request_row.output_document)
        self.assertEqual(request_row.output_document.document_type, 'report')
        self.assertEqual(result['status'], 'completed')
        mock_notify.assert_called_once()
