"""Service layer for financial operations."""

from django.db import models, transaction
from django.db.models import Count, Sum
from django.utils import timezone

from apps.audit.services import AuditService
from apps.cases.models import Case
from apps.cases.services import CaseService
from apps.financial.models import PaymentAuditLog
from apps.notifications.models import NotificationLog
from apps.notifications.services import NotificationService


class FinancialService:
    """Handles payment actions and financial summary calculations."""

    @staticmethod
    @transaction.atomic
    def set_payment_amount(case, amount, actor):
        """Set payment amount for a case."""
        old_amount = case.freelancer_payment_amount
        case.freelancer_payment_amount = amount
        case.payment_status = 'PENDING'
        case.save(update_fields=['freelancer_payment_amount', 'payment_status', 'updated_at'])

        PaymentAuditLog.objects.create(
            changed_by=actor,
            company=case.company,
            case=case,
            old_amount=old_amount,
            new_amount=amount,
            action=PaymentAuditLog.Action.SET,
        )
        AuditService.log(
            company=case.company,
            actor=actor,
            action='payment_set',
            target_type='Case',
            target_id=case.id,
            metadata={
                'old': {'freelancer_payment_amount': str(old_amount) if old_amount is not None else None},
                'new': {'freelancer_payment_amount': str(amount), 'payment_status': case.payment_status},
                'source': 'apps.financial.services.FinancialService.set_payment_amount',
            },
        )
        return case

    @staticmethod
    @transaction.atomic
    def edit_payment_amount(case, amount, actor):
        """Edit existing payment amount for a case."""
        old_amount = case.freelancer_payment_amount
        case.freelancer_payment_amount = amount
        if case.payment_status == 'UNSET':
            case.payment_status = 'PENDING'
        case.save(update_fields=['freelancer_payment_amount', 'payment_status', 'updated_at'])

        PaymentAuditLog.objects.create(
            changed_by=actor,
            company=case.company,
            case=case,
            old_amount=old_amount,
            new_amount=amount,
            action=PaymentAuditLog.Action.EDITED,
        )
        AuditService.log(
            company=case.company,
            actor=actor,
            action='payment_edited',
            target_type='Case',
            target_id=case.id,
            metadata={
                'old': {'freelancer_payment_amount': str(old_amount) if old_amount is not None else None},
                'new': {'freelancer_payment_amount': str(amount), 'payment_status': case.payment_status},
                'source': 'apps.financial.services.FinancialService.edit_payment_amount',
            },
        )
        return case

    @staticmethod
    @transaction.atomic
    def mark_as_paid(case, actor):
        """Mark case payment as paid and emit audit + async notification."""
        if case.freelancer_payment_amount is None:
            raise ValueError('Cannot mark payment as paid when payment amount is not set.')

        old_amount = case.freelancer_payment_amount
        case.payment_status = 'PAID'
        case.paid_at = timezone.now()
        case.save(update_fields=['payment_status', 'paid_at', 'updated_at'])

        # Transition case lifecycle if allowed.
        if case.status != case.Status.PAID:
            try:
                CaseService.transition(case=case, new_status=case.Status.PAID, actor=actor)
            except ValueError:
                # Keep financial mark-as-paid even if state transition isn't allowed.
                pass

        PaymentAuditLog.objects.create(
            changed_by=actor,
            company=case.company,
            case=case,
            old_amount=old_amount,
            new_amount=case.freelancer_payment_amount,
            action=PaymentAuditLog.Action.MARKED_PAID,
        )
        AuditService.log(
            company=case.company,
            actor=actor,
            action='payment_marked_paid',
            target_type='Case',
            target_id=case.id,
            metadata={
                'old': {'freelancer_payment_amount': str(old_amount) if old_amount is not None else None},
                'new': {
                    'freelancer_payment_amount': (
                        str(case.freelancer_payment_amount)
                        if case.freelancer_payment_amount is not None
                        else None
                    ),
                    'payment_status': case.payment_status,
                    'paid_at': case.paid_at.isoformat() if case.paid_at else None,
                },
                'source': 'apps.financial.services.FinancialService.mark_as_paid',
            },
        )

        if case.assigned_to:
            NotificationService.send(
                notification_type=NotificationLog.NotificationType.PAYMENT_MARKED_PAID,
                recipient=case.assigned_to,
                context={
                    'title': f'Payment marked paid: {case.case_id}',
                    'message': f'Payment for case {case.case_id} has been marked as paid.',
                    'case_id': case.case_id,
                    'amount': (
                        str(case.freelancer_payment_amount)
                        if case.freelancer_payment_amount is not None
                        else None
                    ),
                    'paid_at': case.paid_at.isoformat() if case.paid_at else None,
                },
            )
        return case

    @staticmethod
    def company_payout_summary(company_id):
        """Return company-scoped payout summary for dashboard cards."""
        case_qs = Case.objects.filter(
            company_id=company_id,
            is_deleted=False,
        )
        totals = case_qs.aggregate(
            total_cases=Count('id'),
            paid_cases=Count('id', filter=models.Q(payment_status='PAID')),
            pending_cases=Count('id', filter=models.Q(payment_status='PENDING')),
            total_revenue=Sum('client_revenue'),
            total_paid=Sum('freelancer_payment_amount', filter=models.Q(payment_status='PAID')),
            total_pending=Sum('freelancer_payment_amount', filter=models.Q(payment_status='PENDING')),
            total_freelancer_payout=Sum('freelancer_payment_amount'),
        )
        total_revenue = totals['total_revenue'] or 0
        total_freelancer_payout = totals['total_freelancer_payout'] or 0
        return {
            'total_cases': totals['total_cases'] or 0,
            'paid_cases': totals['paid_cases'] or 0,
            'pending_cases': totals['pending_cases'] or 0,
            'total_revenue': total_revenue,
            'total_freelancer_payout': total_freelancer_payout,
            'total_paid': totals['total_paid'] or 0,
            'total_pending': totals['total_pending'] or 0,
            'outstanding_payments': totals['total_pending'] or 0,
            'profit_estimate': total_revenue - total_freelancer_payout,
        }
