"""URL routing for financial API."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.financial.views import PaymentAuditLogViewSet, TransactionViewSet

app_name = 'financial'

router = DefaultRouter()
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'', PaymentAuditLogViewSet, basename='financial')

urlpatterns = [
    path('', include(router.urls)),
]
