"""
apps/documents/tests.py

API tests for document upload, scoping, and secure download behavior.
"""

from urllib.parse import urlparse

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from apps.cases.models import Case
from apps.companies.models import Company, RequestingOrganization
from apps.documents.models import Document
from apps.users.models import User
from apps.verification.models import VerificationType


class DocumentApiTestCase(TestCase):
    """
    Verifies document module requirements:
    - company-scoped visibility
    - file validation by signature
    - signed local download URL handling
    """

    def setUp(self):
        self.client = APIClient()

        self.company_a = Company.objects.create(
            name='Doc Alpha',
            slug='doc-alpha',
            email='alpha-doc@test.com',
            phone='111',
            address='Alpha Street',
            is_active=True,
        )
        self.company_b = Company.objects.create(
            name='Doc Beta',
            slug='doc-beta',
            email='beta-doc@test.com',
            phone='222',
            address='Beta Street',
            is_active=True,
        )

        self.user_a = User.objects.create_user(
            username='doc_user_a',
            email='doc_user_a@test.com',
            password='password123',
            company=self.company_a,
        )
        self.user_b = User.objects.create_user(
            username='doc_user_b',
            email='doc_user_b@test.com',
            password='password123',
            company=self.company_b,
        )

        self.org_a = RequestingOrganization.objects.create(
            company=self.company_a,
            name='Org A',
            code='DOC-ORG-A',
            email='orga@test.com',
            phone='111',
            address='Org A Street',
            is_active=True,
        )
        self.org_b = RequestingOrganization.objects.create(
            company=self.company_b,
            name='Org B',
            code='DOC-ORG-B',
            email='orgb@test.com',
            phone='222',
            address='Org B Street',
            is_active=True,
        )
        self.verification_type = VerificationType.objects.create(
            name='Document Check',
            code='DOC-CHECK',
            description='Document verification',
            default_sla_hours=24,
            is_active=True,
        )

        self.case_a = Case.objects.create(
            company=self.company_a,
            case_id='DOC-CASE-A',
            requesting_organization=self.org_a,
            verification_type=self.verification_type,
            subject_name='Alpha Subject',
        )
        self.case_b = Case.objects.create(
            company=self.company_b,
            case_id='DOC-CASE-B',
            requesting_organization=self.org_b,
            verification_type=self.verification_type,
            subject_name='Beta Subject',
        )

    def _authenticate_as_company_a_user(self):
        token_response = self.client.post(
            '/api/v1/auth/token/',
            {'username': 'doc_user_a', 'password': 'password123'},
            format='json',
        )
        self.assertEqual(token_response.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}")

    @staticmethod
    def _pdf_upload(name='sample.pdf'):
        return SimpleUploadedFile(
            name,
            b'%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF',
            content_type='application/pdf',
        )

    def test_upload_valid_pdf_creates_company_scoped_document(self):
        self._authenticate_as_company_a_user()
        response = self.client.post(
            '/api/v1/documents/',
            {
                'case_id': str(self.case_a.id),
                'document_type': 'evidence',
                'description': 'Supporting evidence',
                'file': self._pdf_upload(),
            },
            format='multipart',
        )

        self.assertEqual(response.status_code, 201)
        document = Document.objects.get(id=response.data['id'])
        self.assertEqual(str(document.company_id), str(self.company_a.id))
        self.assertEqual(document.document_type, 'evidence')
        self.assertEqual(document.file_type, 'application/pdf')

    def test_upload_rejects_invalid_file_signature(self):
        self._authenticate_as_company_a_user()
        invalid_file = SimpleUploadedFile('payload.txt', b'plain-text', content_type='text/plain')
        response = self.client.post(
            '/api/v1/documents/',
            {
                'case_id': str(self.case_a.id),
                'document_type': 'client_doc',
                'file': invalid_file,
            },
            format='multipart',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('Unsupported file type', str(response.data))

    def test_upload_rejects_cross_company_case(self):
        self._authenticate_as_company_a_user()
        response = self.client.post(
            '/api/v1/documents/',
            {
                'case_id': str(self.case_b.id),
                'document_type': 'client_doc',
                'file': self._pdf_upload('cross-company.pdf'),
            },
            format='multipart',
        )

        self.assertEqual(response.status_code, 404)

    def test_download_url_returns_signed_local_link_and_downloads(self):
        self._authenticate_as_company_a_user()
        document = Document.objects.create(
            company=self.company_a,
            case=self.case_a,
            uploaded_by=self.user_a,
            file=self._pdf_upload('downloadable.pdf'),
            file_name='downloadable.pdf',
            file_size=123,
            file_type='application/pdf',
            document_type='report',
        )

        url_response = self.client.get(f'/api/v1/documents/{document.id}/download-url/')
        self.assertEqual(url_response.status_code, 200)
        self.assertIn('url', url_response.data)

        parsed = urlparse(url_response.data['url'])
        secure_path = parsed.path + ('?' + parsed.query if parsed.query else '')
        download_response = self.client.get(secure_path)
        self.assertEqual(download_response.status_code, 200)
        self.assertIn('attachment;', download_response['Content-Disposition'])

    def test_list_endpoint_is_company_scoped(self):
        self._authenticate_as_company_a_user()
        Document.objects.create(
            company=self.company_a,
            case=self.case_a,
            uploaded_by=self.user_a,
            file=self._pdf_upload('a.pdf'),
            file_name='a.pdf',
            file_size=100,
            file_type='application/pdf',
            document_type='client_doc',
        )
        Document.objects.create(
            company=self.company_b,
            case=self.case_b,
            uploaded_by=self.user_b,
            file=self._pdf_upload('b.pdf'),
            file_name='b.pdf',
            file_size=100,
            file_type='application/pdf',
            document_type='client_doc',
        )

        response = self.client.get('/api/v1/documents/')
        self.assertEqual(response.status_code, 200)

        results = response.data['results']
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['file_name'], 'a.pdf')
