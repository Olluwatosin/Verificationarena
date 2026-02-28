"""
apps/permissions/apps.py

Permissions app configuration.
"""

from django.apps import AppConfig


class PermissionsConfig(AppConfig):
    """Configuration for the Permissions app."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.permissions'
