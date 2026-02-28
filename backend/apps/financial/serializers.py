"""Serializers for financial module APIs."""

from decimal import Decimal

from rest_framework import serializers

from apps.financial.models import FinancialSummary, PaymentAuditLog


class PaymentAuditLogSerializer(serializers.ModelSerializer):
    """Read serializer for payment audit logs."""

    case_id = serializers.CharField(source='case.case_id', read_only=True)
    changed_by_email = serializers.EmailField(source='changed_by.email', read_only=True)

    class Meta:
        model = PaymentAuditLog
        fields = [
            'id',
            'company',
            'case',
            'case_id',
            'changed_by',
            'changed_by_email',
            'old_amount',
            'new_amount',
            'action',
            'timestamp',
        ]
        read_only_fields = fields


class SetPaymentSerializer(serializers.Serializer):
    """Input serializer for setting payment amount."""

    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal('0'))


class EditPaymentSerializer(serializers.Serializer):
    """Input serializer for editing payment amount."""

    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal('0'))


class FinancialSummarySerializer(serializers.ModelSerializer):
    """Serializer for monthly financial summary rows."""

    class Meta:
        model = FinancialSummary
        fields = [
            'id',
            'company',
            'year',
            'month',
            'transaction_count',
            'total_amount',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields
