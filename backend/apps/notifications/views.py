"""Notification API views."""

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.notifications.models import NotificationLog
from apps.notifications.serializers import NotificationLogSerializer


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    In-app notification endpoints for authenticated users.

    Routes:
    - GET /api/v1/notifications/ -> unread notifications
    - POST /api/v1/notifications/{id}/read/ -> mark one notification as read
    - POST /api/v1/notifications/read-all/ -> mark all unread notifications as read
    """

    serializer_class = NotificationLogSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return unread notifications in current request company scope."""
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return NotificationLog.objects.none()

        return NotificationLog.objects.filter(
            recipient=self.request.user,
            company_id=self.request.company_id,
            is_read=False,
        ).order_by('-created_at')

    @action(detail=True, methods=['post'])
    def read(self, request, pk=None):
        """Mark a single notification as read."""
        notification = self.get_object()
        if not notification.is_read:
            notification.is_read = True
            metadata = dict(notification.metadata or {})
            metadata['read_at'] = timezone.now().isoformat()
            notification.metadata = metadata
            notification.save(update_fields=['is_read', 'metadata', 'updated_at'])

        return Response(self.get_serializer(notification).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'], url_path='read-all')
    def read_all(self, request):
        """Mark all unread notifications for current user as read."""
        notifications = self.get_queryset()
        notification_ids = list(notifications.values_list('id', flat=True))
        updated_count = notifications.update(is_read=True)
        if notification_ids:
            NotificationLog.objects.filter(id__in=notification_ids).update(updated_at=timezone.now())

        return Response(
            {'message': 'Notifications marked as read', 'updated_count': updated_count},
            status=status.HTTP_200_OK,
        )
