"""Tests for in-app notification APIs."""

from django.test import TestCase
from rest_framework.test import APIClient

from apps.companies.models import Company
from apps.notifications.models import NotificationLog
from apps.users.models import User


class NotificationApiTestCase(TestCase):
    """Integration tests for unread/read notification endpoints."""

    def setUp(self):
        self.client = APIClient()
        self.company = Company.objects.create(
            name='Notify Corp',
            slug='notify-corp',
            email='ops@notify.test',
            phone='123',
            address='Notify Street',
            is_active=True,
        )
        self.other_company = Company.objects.create(
            name='Other Corp',
            slug='other-corp',
            email='ops@other.test',
            phone='321',
            address='Other Street',
            is_active=True,
        )

        self.user = User.objects.create_user(
            username='notify_user',
            email='notify_user@test.com',
            password='password123',
            company=self.company,
        )
        self.other_user = User.objects.create_user(
            username='other_user',
            email='other_user@test.com',
            password='password123',
            company=self.other_company,
        )

        token_response = self.client.post(
            '/api/v1/auth/token/',
            {'username': 'notify_user', 'password': 'password123'},
            format='json',
        )
        access_token = token_response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {access_token}')

    def test_list_returns_only_unread_notifications_for_current_user(self):
        unread = NotificationLog.objects.create(
            company=self.company,
            recipient=self.user,
            notification_type=NotificationLog.NotificationType.CASE_ASSIGNED,
            title='Assigned',
            message='Case assigned',
            is_read=False,
            metadata={},
        )
        NotificationLog.objects.create(
            company=self.company,
            recipient=self.user,
            notification_type=NotificationLog.NotificationType.CASE_ASSIGNED,
            title='Read',
            message='Already read',
            is_read=True,
            metadata={},
        )
        NotificationLog.objects.create(
            company=self.other_company,
            recipient=self.other_user,
            notification_type=NotificationLog.NotificationType.CASE_ASSIGNED,
            title='Other',
            message='Other company',
            is_read=False,
            metadata={},
        )

        response = self.client.get('/api/v1/notifications/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], str(unread.id))

    def test_read_and_read_all_endpoints_mark_notifications(self):
        notification_1 = NotificationLog.objects.create(
            company=self.company,
            recipient=self.user,
            notification_type=NotificationLog.NotificationType.REPORT_READY,
            title='R1',
            message='Report 1 ready',
            metadata={},
        )
        notification_2 = NotificationLog.objects.create(
            company=self.company,
            recipient=self.user,
            notification_type=NotificationLog.NotificationType.REPORT_READY,
            title='R2',
            message='Report 2 ready',
            metadata={},
        )

        read_response = self.client.post(f'/api/v1/notifications/{notification_1.id}/read/')
        self.assertEqual(read_response.status_code, 200)
        notification_1.refresh_from_db()
        self.assertTrue(notification_1.is_read)

        read_all_response = self.client.post('/api/v1/notifications/read-all/')
        self.assertEqual(read_all_response.status_code, 200)
        notification_2.refresh_from_db()
        self.assertTrue(notification_2.is_read)
