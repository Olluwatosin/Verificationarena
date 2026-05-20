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
    path('my-perms/', UserCompanyPermissionViewSet.as_view({'get': 'my_permissions'}), name='my-perms'),
    path('', include(router.urls)),
]
