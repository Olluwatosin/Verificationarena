"""
apps/permissions/urls.py

URL routing for permissions API.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.permissions.views import UserCompanyPermissionViewSet

router = DefaultRouter()
router.register(r'permissions', UserCompanyPermissionViewSet, basename='permission')

urlpatterns = [
    path('', include(router.urls)),
]
