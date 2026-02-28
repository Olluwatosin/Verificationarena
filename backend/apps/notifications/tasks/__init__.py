"""apps/notifications/tasks/__init__.py

Notification-related Celery tasks.
"""

from .delivery import send_sla_breach_notification

__all__ = ('send_sla_breach_notification',)
