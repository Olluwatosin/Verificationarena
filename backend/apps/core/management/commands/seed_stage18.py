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
from decimal import Decimal
import uuid

User = get_user_model()
fake = Faker()

class Command(BaseCommand):
    help = 'Stage 18: Master Global Seed & Test Environment'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Stage 18 Seeding started...')
        
        # 1. Reference Data
        company, _ = Company.objects.get_or_create(
            slug='global-verif-inc',
            defaults={'name': 'Global Verification Inc', 'email': 'ceo@globalverif.com', 'is_active': True}
        )
        
        vt, _ = VerificationType.objects.get_or_create(
            code='IDENTITY',
            defaults={'name': 'Identity Verification', 'default_sla_hours': 48}
        )
        
        req_org, _ = RequestingOrganization.objects.get_or_create(
            company=company,
            code='GLOBAL_HR',
            defaults={'name': 'Global HR Services', 'contact_person': 'Alex Global'}
        )

        def create_staff(username, email, role, region='', can_claim=True):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': username.capitalize(),
                    'last_name': 'Staff',
                    'company': company,
                    'assigned_region': region,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            else:
                user.assigned_region = region
                user.save()
                
            UserCompanyPermission.objects.update_or_create(
                user=user,
                company=company,
                defaults={
                    'role': role,
                    'can_view_financial': True,
                    'can_create_case': True,
                    'can_claim_case': can_claim,
                    'can_assign_case': True,
                    'can_approve_submission': True,
                    'can_complete_case': True,
                    'can_deliver_case': True,
                    'is_active': True
                }
            )
            return user

        # 2. Create Staff Accounts
        # Admins
        admin1 = create_staff('admin1', 'admin1@globalverif.com', 'ADMIN')
        admin2 = create_staff('admin2', 'admin2@globalverif.com', 'ADMIN')
        admin3 = create_staff('admin3', 'admin3@globalverif.com', 'ADMIN')
        
        # Operations (Lagos/Nigeria, Nairobi/Kenya, Accra/Ghana)
        ops_lagos = create_staff('ops_lagos', 'ops_lagos@globalverif.com', 'MANAGER', region='Nigeria')
        ops_nairobi = create_staff('ops_nairobi', 'ops_nairobi@globalverif.com', 'MANAGER', region='Kenya')
        ops_accra = create_staff('ops_accra', 'ops_accra@globalverif.com', 'MANAGER', region='Ghana')
        
        # Freelancers
        field_lagos = create_staff('field_lagos', 'field_lagos@globalverif.com', 'AGENT', region='Nigeria', can_claim=False)
        field_nairobi = create_staff('field_nairobi', 'field_nairobi@globalverif.com', 'AGENT', region='Kenya', can_claim=False)
        field_accra = create_staff('field_accra', 'field_accra@globalverif.com', 'AGENT', region='Ghana', can_claim=False)

        # 3. Apex Case Generation (10 cases)
        cases_to_create = [
            # 2 NEW: Status POSTED_BY_CEO (Waiting in the Global Pool)
            {'id': 'GBL-NEW-001', 'status': Case.Status.POSTED_BY_CEO, 'region': '', 'country': 'Nigeria'},
            {'id': 'GBL-NEW-002', 'status': Case.Status.POSTED_BY_CEO, 'region': '', 'country': 'Kenya'},
            
            # 3 ADMIN: Status ADMIN_CLAIMED (Assigned to admin1)
            {'id': 'GBL-ADM-001', 'status': Case.Status.ADMIN_CLAIMED, 'region': 'Nigeria', 'admin': admin1, 'country': 'Nigeria'},
            {'id': 'GBL-ADM-002', 'status': Case.Status.ADMIN_CLAIMED, 'region': 'Kenya', 'admin': admin1, 'country': 'Kenya'},
            {'id': 'GBL-ADM-003', 'status': Case.Status.ADMIN_CLAIMED, 'region': 'Ghana', 'admin': admin1, 'country': 'Ghana'},
            
            # 3 REGIONAL: Status REGIONAL_POOL (Waiting in the Nairobi and Accra pools)
            {'id': 'GBL-REG-001', 'status': Case.Status.REGIONAL_POOL, 'region': 'Kenya', 'country': 'Kenya'},
            {'id': 'GBL-REG-002', 'status': Case.Status.REGIONAL_POOL, 'region': 'Ghana', 'country': 'Ghana'},
            {'id': 'GBL-REG-003', 'status': Case.Status.REGIONAL_POOL, 'region': 'Ghana', 'country': 'Ghana'},
            
            # 2 COMPLETED: High-quality test cases
            {'id': 'GBL-CPT-001', 'status': Case.Status.COMPLETED, 'region': 'Nigeria', 'country': 'Nigeria'},
            {'id': 'GBL-CPT-002', 'status': Case.Status.COMPLETED, 'region': 'Kenya', 'country': 'Kenya'},
        ]

        created_cases = []
        for c_data in cases_to_create:
            case = Case.objects.create(
                company=company,
                case_id=c_data['id'],
                requesting_organization=req_org,
                verification_type=vt,
                subject_name=fake.name(),
                status=c_data['status'],
                assigned_region=c_data['region'],
                country=c_data['country'],
                assigned_admin=c_data.get('admin'),
                client_revenue=Decimal('1000.00'),
                freelancer_payment_amount=Decimal('400.00')
            )
            created_cases.append(case)

        # 4. Financial Vault: Seed 5 AWAITING_CEO_APPROVAL transactions
        for i in range(5):
            case = created_cases[i % len(created_cases)]
            Transaction.objects.create(
                company=company,
                case=case,
                amount=Decimal('1000.00'),
                transaction_type=Transaction.TransactionType.REVENUE,
                status=Transaction.Status.AWAITING_CEO_APPROVAL,
                created_by=admin1
            )

        self.stdout.write(self.style.SUCCESS('✅ Stage 18 Seed Complete.'))
        self.stdout.write('\nCredentials (Password: password123):')
        self.stdout.write('--- Admins ---')
        self.stdout.write('admin1, admin2, admin3')
        self.stdout.write('--- Operations ---')
        self.stdout.write('ops_lagos (Nigeria), ops_nairobi (Kenya), ops_accra (Ghana)')
        self.stdout.write('--- Freelancers ---')
        self.stdout.write('field_lagos (Nigeria), field_nairobi (Kenya), field_accra (Ghana)')
