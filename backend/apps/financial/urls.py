"""URL routing for financial API."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.financial.views import PaymentAuditLogViewSet

app_name = 'financial'

router = DefaultRouter()
router.register(r'', PaymentAuditLogViewSet, basename='financial')

urlpatterns = [
    path('', include(router.urls)),
]
