"""
apps/documents/urls.py

URL routing for document upload and secure retrieval endpoints.
"""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.documents.views import DocumentViewSet, SecureDocumentDownloadView

app_name = 'documents'

router = DefaultRouter()
router.register(r'', DocumentViewSet, basename='documents')

urlpatterns = [
    path('secure-download/', SecureDocumentDownloadView.as_view(), name='secure-download'),
    path('', include(router.urls)),
]
