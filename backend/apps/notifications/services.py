"""Central notification service for email + in-app delivery."""

from apps.notifications.tasks import send_notification


class NotificationService:
    """Service layer entrypoint for all outgoing notifications."""

    @staticmethod
    def send(notification_type, recipient, context, send_in_app=True):
        """
        Enqueue a notification for asynchronous processing.

        Args:
            notification_type (str): Notification type enum value.
            recipient (User): Target recipient user.
            context (dict): Context payload for message/template rendering.
            send_in_app (bool): Whether to create an in-app NotificationLog.
        """
        if recipient is None or recipient.company_id is None:
            return None

        return send_notification.delay(
            notification_type=notification_type,
            recipient_id=str(recipient.id),
            company_id=str(recipient.company_id),
            context=context or {},
            send_in_app=send_in_app,
        )
