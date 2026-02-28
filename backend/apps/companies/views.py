"""
apps/companies/views.py

Views for Company management.
No business logic here — all operations delegated to service layer.
"""

from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Company
from .serializers import CompanySerializer


class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Company model.
    
    Provides read-only access to company information.
    Users can only view their own company data.
    """
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        Returns company queryset scoped to authenticated user.
        
        Returns:
            QuerySet: Filtered Company queryset
        """
        if self.request.user.is_superuser:
            return Company.objects.all()
        return Company.objects.filter(id=self.request.company_id)
