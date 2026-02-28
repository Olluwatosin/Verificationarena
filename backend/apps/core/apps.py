"""
apps/core/apps.py

Core app configuration.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """
    Configuration for the Core app.
    
    Provides shared utilities, middleware, and base models for all VeriFlow apps.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'
