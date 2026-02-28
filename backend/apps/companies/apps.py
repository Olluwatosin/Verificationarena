"""
apps/companies/apps.py

Companies app configuration.
"""

from django.apps import AppConfig


class CompaniesConfig(AppConfig):
    """
    Configuration for the Companies app.
    
    Manages company entities in the multi-tenant system.
    """
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.companies'
