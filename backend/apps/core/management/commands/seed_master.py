from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.companies.models import Company, RequestingOrganization
from apps.verification.models import VerificationType, IssuingAuthority
from apps.permissions.models import UserCompanyPermission
from apps.cases.models import Case
from apps.financial.models import Transaction
from apps.cases.services import CaseService
from faker import Faker
import uuid
from decimal import Decimal

User = get_user_model()
fake = Faker()

class Command(BaseCommand):
    help = 'Master seed for VeriFlow Stage 10 audit'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Master seeding started...')
        
        # 1. Verification Reference Data
        vt, _ = VerificationType.objects.get_or_create(
            code='EMPLOYMENT',
            defaults={'name': 'Employment Verification', 'default_sla_hours': 72}
        )
        auth, _ = IssuingAuthority.objects.get_or_create(
            code='GENERIC',
            defaults={'name': 'Generic Authority', 'authority_type': 'GOVERNMENT', 'country': 'Nigeria'}
        )

        # 2. Companies
        client_company, _ = Company.objects.get_or_create(
            slug='client-corp',
            defaults={'name': 'Client Corporation', 'email': 'ceo@clientcorp.com', 'is_active': True}
        )
        freelancer_agency, _ = Company.objects.get_or_create(
            slug='agency-pro',
            defaults={'name': 'Freelancer Agency Pro', 'email': 'ceo@agencypro.com', 'is_active': True}
        )

        # 3. Requesting Org
        req_org, _ = RequestingOrganization.objects.get_or_create(
            company=client_company,
            code='HR_DEPT',
            defaults={'name': 'HR Department', 'contact_person': 'Jane Doe'}
        )

        # 4. Users
        def create_user(username, email, company, role, is_ceo=False):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': fake.first_name(),
                    'last_name': fake.last_name(),
                    'company': company,
                    'is_ceo': is_ceo,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            else:
                user.is_ceo = is_ceo
                user.save()
            
            UserCompanyPermission.objects.get_or_create(
                user=user,
                company=company,
                defaults={
                    'role': role,
                    'is_ceo': is_ceo,
                    'can_view_financial': True,
                    'can_set_payment': True,
                    'can_mark_paid': True,
                    'can_create_case': True,
                    'can_claim_case': True,
                    'can_assign_case': True,
                    'can_approve_submission': True,
                    'can_complete_case': True,
                    'can_deliver_case': True,
                    'is_active': True
                }
            )
            return user

        client_ceo = create_user('client_ceo', 'ceo@clientcorp.com', client_company, 'CEO', True)
        client_admin = create_user('client_admin', 'admin@clientcorp.com', client_company, 'ADMIN')
        
        agency_ceo = create_user('agency_ceo', 'ceo@agencypro.com', freelancer_agency, 'CEO', True)
        freelancer = create_user('freelancer_1', 'freelancer@agencypro.com', freelancer_agency, 'AGENT')

        # 5. Cases
        stages = [
            (Case.Status.NEW, 2),
            (Case.Status.IN_PROGRESS, 3),
            (Case.Status.FIELD_EXCEPTION, 2),
            (Case.Status.PENDING_ADMIN_APPROVAL, 2), # Map to AWAITING_CEO_APPROVAL in prompt
            (Case.Status.READY_FOR_CEO_DISPATCH, 1)
        ]

        case_count = 1
        for status, count in stages:
            for _ in range(count):
                case_id = f'VF-{case_count:03d}'
                case = Case.objects.create(
                    company=client_company,
                    case_id=case_id,
                    requesting_organization=req_org,
                    verification_type=vt,
                    subject_name=fake.name(),
                    status=status,
                    assigned_to=freelancer if status != Case.Status.NEW else None,
                    client_revenue=Decimal('500.00'),
                    freelancer_payment_amount=Decimal('200.00')
                )
                
                # 6. Transactions
                Transaction.objects.create(
                    company=client_company,
                    case=case,
                    amount=Decimal('500.00'),
                    transaction_type=Transaction.TransactionType.REVENUE,
                    status=Transaction.Status.AWAITING_CEO_APPROVAL,
                    created_by=client_admin
                )
                
                Transaction.objects.create(
                    company=client_company,
                    case=case,
                    amount=Decimal('200.00'),
                    transaction_type=Transaction.TransactionType.PAYOUT,
                    status=Transaction.Status.AWAITING_CEO_APPROVAL,
                    created_by=client_admin
                )
                
                case_count += 1

        self.stdout.write(self.style.SUCCESS(f'✅ Seeded {case_count-1} cases and 20 transactions.'))
        self.stdout.write('  Client CEO: client_ceo / password123')
        self.stdout.write('  Agency CEO: agency_ceo / password123')
