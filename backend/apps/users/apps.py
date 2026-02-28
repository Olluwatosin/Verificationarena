"""
apps/users/apps.py

Users app configuration.
"""

from django.apps import AppConfig


class UsersConfig(AppConfig):
    """
    Configuration for the Users app.
    
    Manages user authentication and company association.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.users'
