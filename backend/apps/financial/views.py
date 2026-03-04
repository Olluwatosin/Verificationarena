"""Financial API views."""

import csv

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.cases.models import Case
from apps.financial.filters import PaymentAuditLogFilter
from apps.financial.models import FinancialSummary, PaymentAuditLog
from apps.financial.serializers import (
    EditPaymentSerializer,
    FinancialSummarySerializer,
    PaymentAuditLogSerializer,
    SetPaymentSerializer,
)
from apps.financial.services import FinancialService
from apps.permissions.permissions import (
    CanExportFinancial,
    CanMarkPaid,
    CanSetPayment,
    CanViewFinancial,
)


class PaymentAuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only payment audit log endpoint with financial actions."""

    serializer_class = PaymentAuditLogSerializer
    filterset_class = PaymentAuditLogFilter
    permission_classes = [IsAuthenticated, CanViewFinancial]

    def get_queryset(self):
        if not hasattr(self.request, 'company_id') or not self.request.company_id:
            return PaymentAuditLog.objects.none()
        return PaymentAuditLog.objects.filter(company_id=self.request.company_id).select_related(
            'company', 'case', 'changed_by'
        ).order_by('-timestamp')

    def get_permissions(self):
        if self.action in ['set_payment', 'edit_payment']:
            return [IsAuthenticated(), CanSetPayment()]
        if self.action == 'mark_paid':
            return [IsAuthenticated(), CanMarkPaid()]
        if self.action == 'export_csv':
            return [IsAuthenticated(), CanExportFinancial()]
        return [permission() for permission in self.permission_classes]

    def _get_company_case(self, case_id):
        return get_object_or_404(
            Case,
            id=case_id,
            company_id=self.request.company_id,
            is_deleted=False,
        )

    @action(detail=False, methods=['post'], url_path='set-payment/(?P<case_id>[^/.]+)')
    def set_payment(self, request, case_id=None):
        serializer = SetPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        case = self._get_company_case(case_id)
        case = FinancialService.set_payment_amount(case, serializer.validated_data['amount'], request.user)
        return Response(
            {
                'case_id': case.case_id,
                'freelancer_payment_amount': case.freelancer_payment_amount,
                'payment_status': case.payment_status,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['post'], url_path='edit-payment/(?P<case_id>[^/.]+)')
    def edit_payment(self, request, case_id=None):
        serializer = EditPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        case = self._get_company_case(case_id)
        case = FinancialService.edit_payment_amount(case, serializer.validated_data['amount'], request.user)
        return Response(
            {
                'case_id': case.case_id,
                'freelancer_payment_amount': case.freelancer_payment_amount,
                'payment_status': case.payment_status,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['post'], url_path='mark-paid/(?P<case_id>[^/.]+)')
    def mark_paid(self, request, case_id=None):
        case = self._get_company_case(case_id)
        try:
            case = FinancialService.mark_as_paid(case, request.user)
        except ValueError as exc:
            return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(
            {
                'case_id': case.case_id,
                'freelancer_payment_amount': case.freelancer_payment_amount,
                'payment_status': case.payment_status,
                'paid_at': case.paid_at,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=['get'], url_path='summary')
    def summary(self, request):
        summary = FinancialService.company_payout_summary(request.company_id)

        now = timezone.now()
        monthly = FinancialSummary.objects.filter(
            company_id=request.company_id,
            year=now.year,
            month=now.month,
        ).first()
        summary['monthly_summary'] = (
            FinancialSummarySerializer(monthly).data if monthly else None
        )
        return Response(summary, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'], url_path='export')
    def export_csv(self, request):
        """Export company payment records as downloadable CSV."""
        cases = Case.objects.filter(
            company_id=request.company_id,
            is_deleted=False,
            freelancer_payment_amount__isnull=False,
        ).select_related('assigned_to', 'company').order_by('-updated_at')

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="financial_export.csv"'
        writer = csv.writer(response)
        writer.writerow(['case_id', 'freelancer', 'amount', 'status', 'paid_date', 'company'])

        for case in cases:
            freelancer = case.assigned_to.email if case.assigned_to else ''
            writer.writerow([
                case.case_id,
                freelancer,
                case.freelancer_payment_amount,
                case.payment_status,
                case.paid_at.isoformat() if case.paid_at else '',
                case.company.name,
            ])

        return response
