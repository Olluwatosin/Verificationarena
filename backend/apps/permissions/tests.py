"""apps/permissions/tests.py

Tests for dynamic permission engine.
"""

from django.test import TestCase
from rest_framework.test import APIClient

from apps.audit.models import AuditLog
from apps.companies.models import Company
from apps.permissions.models import UserCompanyPermission
from apps.users.models import User


class UserCompanyPermissionModelTestCase(TestCase):
    def setUp(self):
        self.company = Company.objects.create(
            name='Acme',
            slug='acme',
            email='contact@acme.test',
            phone='123',
            address='Acme Street',
            is_active=True,
        )
        self.user = User.objects.create_user(
            username='alice',
            email='alice@acme.test',
            password='password123',
            company=self.company,
        )

    def test_ceo_override_allows_any_feature_flag(self):
        permission = UserCompanyPermission.objects.create(
            user=self.user,
            company=self.company,
            role='CEO',
            can_view_financial=False,
            can_set_payment=False,
            can_mark_paid=False,
            can_export_financial=False,
            can_assign_case=False,
            can_approve_submission=False,
            can_generate_report=False,
            can_reopen_case=False,
            is_active=True,
        )

        self.assertTrue(permission.has_permission('can_view_financial'))
        self.assertTrue(permission.has_permission('can_generate_report'))

    def test_permission_changes_are_logged_to_audit(self):
        permission = UserCompanyPermission.objects.create(
            user=self.user,
            company=self.company,
            role='MANAGER',
            is_active=True,
        )

        permission.can_view_financial = True
        permission.can_generate_report = True
        permission.save()

        logs = AuditLog.objects.filter(
            target_type='Permission',
            target_id=permission.id,
        ).order_by('created_at')

        self.assertGreaterEqual(logs.count(), 2)
        self.assertEqual(logs.first().action, 'permission_create')

        update_log = logs.filter(action='permission_update').last()
        self.assertIsNotNone(update_log)
        self.assertIn('old', update_log.metadata)
        self.assertIn('new', update_log.metadata)
        self.assertIn('can_view_financial', update_log.metadata['old'])
        self.assertIn('can_view_financial', update_log.metadata['new'])


class UserCompanyPermissionScopeApiTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.company_a = Company.objects.create(
            name='Alpha Inc',
            slug='alpha-inc',
            email='ops@alpha.test',
            phone='111',
            address='Alpha Street',
            is_active=True,
        )
        self.company_b = Company.objects.create(
            name='Beta Inc',
            slug='beta-inc',
            email='ops@beta.test',
            phone='222',
            address='Beta Street',
            is_active=True,
        )

        self.user_a = User.objects.create_user(
            username='user_a',
            email='user_a@alpha.test',
            password='password123',
            company=self.company_a,
        )
        self.user_b = User.objects.create_user(
            username='user_b',
            email='user_b@beta.test',
            password='password123',
            company=self.company_b,
        )

        self.permission_a = UserCompanyPermission.objects.create(
            user=self.user_a,
            company=self.company_a,
            role='MANAGER',
            can_view_financial=True,
            can_manage_permissions=True,
            is_active=True,
        )
        self.permission_b = UserCompanyPermission.objects.create(
            user=self.user_b,
            company=self.company_b,
            role='VIEWER',
            can_view_financial=False,
            is_active=True,
        )

    def _auth_as_user_a(self):
        token_response = self.client.post(
            '/api/v1/auth/token/',
            {'username': 'user_a', 'password': 'password123'},
            format='json',
        )
        self.assertEqual(token_response.status_code, 200)
        access = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')

    def test_user_cannot_read_permissions_from_other_company(self):
        self._auth_as_user_a()

        response = self.client.get('/api/v1/permissions/permissions/')
        self.assertEqual(response.status_code, 200)

        results = response.data['results']
        ids = {item['id'] for item in results}

        self.assertIn(str(self.permission_a.id), ids)
        self.assertNotIn(str(self.permission_b.id), ids)

    def test_user_cannot_update_permissions_outside_company_scope(self):
        self._auth_as_user_a()

        response = self.client.patch(
            f'/api/v1/permissions/permissions/{self.permission_b.id}/',
            {'role': 'ADMIN'},
            format='json',
        )
        self.assertEqual(response.status_code, 404)

        self.permission_b.refresh_from_db()
        self.assertEqual(self.permission_b.role, 'VIEWER')

    def test_user_cannot_create_permission_for_user_outside_company(self):
        self._auth_as_user_a()

        response = self.client.post(
            '/api/v1/permissions/permissions/',
            {
                'user_email': self.user_b.email,
                'role': 'MANAGER',
                'can_view_financial': True,
                'is_active': True,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            UserCompanyPermission.objects.filter(
                user=self.user_b,
                company=self.company_a,
            ).exists()
        )
