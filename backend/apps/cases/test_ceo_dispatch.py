
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from apps.cases.models import Case
from apps.permissions.models import UserCompanyPermission
from apps.documents.models import Document
from apps.companies.models import Company, RequestingOrganization
from apps.users.models import User
from apps.verification.models import VerificationType
from django.utils import timezone

class TestCEODispatch(APITestCase):
    def setUp(self):
        self.company = Company.objects.create(name="CEO Test Co")
        self.req_org = RequestingOrganization.objects.create(company=self.company, name="Req Org")
        self.v_type = VerificationType.objects.create(name="ID Check", code="ID_CHECK")
        
        self.ceo_user = User.objects.create_user(
            username="ceo", email="ceo@test.com", password="password", company=self.company, is_ceo=True
        )
        self.perm = UserCompanyPermission.objects.create(
            user=self.ceo_user, company=self.company, role='CEO', is_ceo=True
        )
        
        self.case = Case.objects.create(
            company=self.company,
            case_id="CEO-DISPATCH-001",
            requesting_organization=self.req_org,
            verification_type=self.v_type,
            subject_name="CEO Subject",
            status=Case.Status.COMPLETED
        )

    def test_review_package_endpoint(self):
        self.client.force_authenticate(user=self.ceo_user)
        # Mock some verified docs
        Document.objects.create(
            company=self.company,
            case=self.case,
            file_name="verified_id.png",
            file_size=1024,
            file_type="image/png",
            is_verified=True,
            verified_at=timezone.now()
        )
        
        url = reverse('cases:case-review-package', kwargs={'pk': self.case.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('verified_documents', response.data)
        self.assertEqual(len(response.data['verified_documents']), 1)
        self.assertIn('report_draft', response.data)

    def test_dispatch_to_client_endpoint(self):
        self.client.force_authenticate(user=self.ceo_user)
        url = reverse('cases:case-dispatch-to-client', kwargs={'pk': self.case.id})
        data = {
            'client_email': 'client@example.com',
            'executive_summary': 'Verification successful. Everything looks good.'
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.case.refresh_from_db()
        self.assertEqual(self.case.status, Case.Status.SENT)
        self.assertEqual(self.case.remarks, 'Verification successful. Everything looks good.')

    def test_dispatch_to_client_non_ceo(self):
        staff_user = User.objects.create_user(
            username="staff", email="staff@test.com", password="password", company=self.company
        )
        UserCompanyPermission.objects.create(
            user=staff_user, company=self.company, is_ceo=False
        )
        
        self.client.force_authenticate(user=staff_user)
        url = reverse('cases:case-dispatch-to-client', kwargs={'pk': self.case.id})
        data = {
            'client_email': 'client@example.com',
            'executive_summary': 'Not a CEO summary.'
        }
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
