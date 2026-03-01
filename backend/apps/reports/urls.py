"""
apps/reports/urls.py

URL routing for report generation and download APIs.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.reports.views import ReportViewSet

app_name = 'reports'

router = DefaultRouter()
router.register(r'', ReportViewSet, basename='reports')

urlpatterns = [
    path('', include(router.urls)),
]
