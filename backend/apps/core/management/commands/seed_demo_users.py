"""
Management command to seed demo users with different roles and permissions.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.companies.models import Company
from apps.permissions.models import UserCompanyPermission
from apps.cases.models import Case
from apps.verification.models import VerificationType

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed demo users with different roles and sample cases'

    def handle(self, *args, **options):
        self.stdout.write('Creating demo users...')

        # Get or create company
        company, _ = Company.objects.get_or_create(
            name='Demo Company',
            defaults={
                'email': 'demo@veriflow.com',
                'phone': '+1234567890',
                'address': '123 Demo Street',
            }
        )

        # Get or create requesting organization
        from apps.companies.models import RequestingOrganization, Team
        req_org, _ = RequestingOrganization.objects.get_or_create(
            name='Demo Client Org',
            company=company,
            defaults={
                'email': 'client@demo.com',
                'phone': '+1234567890',
            }
        )
        team, _ = Team.objects.get_or_create(
            company=company,
            code='OPS',
            defaults={
                'name': 'Operations Team',
                'description': 'Default operations team',
                'is_active': True,
            },
        )

        # Get verification type
        verification_type = VerificationType.objects.first()

        # Create CEO
        ceo_user, created = User.objects.get_or_create(
            username='ceo',
            email='ceo@demo.com',
            defaults={
                'first_name': 'John',
                'last_name': 'CEO',
                'company': company,
            }
        )
        if created:
            ceo_user.set_password('password123')
            ceo_user.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Created CEO: ceo / password123'))

        UserCompanyPermission.objects.get_or_create(
            user=ceo_user,
            company=company,
            defaults={
                'role': 'CEO',
                'can_view_financial': True,
                'can_set_payment': True,
                'can_mark_paid': True,
                'can_export_financial': True,
                'can_assign_case': True,
                'can_approve_submission': True,
                'can_reopen_case': True,
                'can_generate_report': True,
                'is_active': True,
            }
        )

        # Create Admin
        admin_user, created = User.objects.get_or_create(
            username='admin_user',
            email='admin@demo.com',
            defaults={
                'first_name': 'Sarah',
                'last_name': 'Admin',
                'company': company,
            }
        )
        if created:
            admin_user.set_password('password123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Created Admin: admin_user / password123'))

        UserCompanyPermission.objects.get_or_create(
            user=admin_user,
            company=company,
            defaults={
                'role': 'ADMIN',
                'can_view_financial': True,
                'can_set_payment': True,
                'can_mark_paid': True,
                'can_export_financial': True,
                'can_assign_case': True,
                'can_approve_submission': True,
                'can_reopen_case': True,
                'can_generate_report': True,
                'is_active': True,
            }
        )

        # Create Manager (Operations)
        manager_user, created = User.objects.get_or_create(
            username='operations',
            email='operations@demo.com',
            defaults={
                'first_name': 'Mike',
                'last_name': 'Operations',
                'company': company,
            }
        )
        if created:
            manager_user.set_password('password123')
            manager_user.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Created Operations: operations / password123'))

        UserCompanyPermission.objects.get_or_create(
            user=manager_user,
            company=company,
            defaults={
                'role': 'MANAGER',
                'can_view_financial': False,
                'can_set_payment': False,
                'can_mark_paid': False,
                'can_export_financial': False,
                'can_assign_case': True,
                'can_approve_submission': True,
                'can_reopen_case': True,
                'can_generate_report': False,
                'is_active': True,
            }
        )

        # Create Freelancer (Agent)
        freelancer_user, created = User.objects.get_or_create(
            username='freelancer',
            email='freelancer@demo.com',
            defaults={
                'first_name': 'Alex',
                'last_name': 'Freelancer',
                'company': company,
            }
        )
        if created:
            freelancer_user.set_password('password123')
            freelancer_user.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Created Freelancer: freelancer / password123'))

        UserCompanyPermission.objects.get_or_create(
            user=freelancer_user,
            company=company,
            defaults={
                'role': 'AGENT',
                'can_view_financial': False,
                'can_set_payment': False,
                'can_mark_paid': False,
                'can_export_financial': False,
                'can_assign_case': False,
                'can_approve_submission': False,
                'can_reopen_case': False,
                'can_generate_report': False,
                'is_active': True,
            }
        )

        # Create sample cases
        self.stdout.write('\nCreating sample cases...')
        
        case_data = [
            {'status': 'NEW', 'subject': 'John Doe', 'priority': 'HIGH', 'payment_status': 'PENDING', 'country': 'Nigeria', 'state': 'Lagos', 'mode': 'ONLINE'},
            {'status': 'READY_FOR_ASSIGNMENT', 'subject': 'Jane Smith', 'priority': 'MEDIUM', 'payment_status': 'PENDING', 'country': 'Nigeria', 'state': 'Abuja', 'mode': 'ONSITE'},
            {'status': 'ASSIGNED', 'subject': 'Bob Johnson', 'priority': 'HIGH', 'assigned_to': freelancer_user, 'payment_status': 'PENDING', 'country': 'Ghana', 'state': 'Accra', 'mode': 'ONLINE'},
            {'status': 'IN_PROGRESS', 'subject': 'Alice Brown', 'priority': 'URGENT', 'assigned_to': freelancer_user, 'payment_status': 'PENDING', 'country': 'Kenya', 'state': 'Nairobi', 'mode': 'ONSITE'},
            {'status': 'PENDING_OPERATION_APPROVAL', 'subject': 'Charlie Wilson', 'priority': 'MEDIUM', 'assigned_to': freelancer_user, 'payment_status': 'PENDING', 'country': 'Nigeria', 'state': 'Port Harcourt', 'mode': 'ONLINE'},
            {'status': 'COMPLETED', 'subject': 'Diana Davis', 'priority': 'LOW', 'freelancer_payment_amount': 150.00, 'client_revenue': 250.00, 'payment_status': 'PENDING', 'country': 'South Africa', 'state': 'Cape Town', 'mode': 'ONSITE'},
            {'status': 'PAID', 'subject': 'Eve Martinez', 'priority': 'MEDIUM', 'freelancer_payment_amount': 200.00, 'client_revenue': 350.00, 'payment_status': 'PAID', 'country': 'Nigeria', 'state': 'Ibadan', 'mode': 'ONLINE'},
        ]

        for idx, case_info in enumerate(case_data, 1):
            Case.objects.get_or_create(
                case_id=f'CASE-{idx:04d}',
                company=company,
                defaults={
                    'verification_type': verification_type,
                    'requesting_organization': req_org,
                    'subject_name': case_info['subject'],
                    'subject_email': f"{case_info['subject'].lower().replace(' ', '.')}@example.com",
                    'subject_phone': f'+1234567{idx:03d}',
                    'subject_country': case_info.get('country', ''),
                    'subject_state': case_info.get('state', ''),
                    'verification_mode': case_info.get('mode', 'ONLINE'),
                    'status': case_info['status'],
                    'team': team,
                    'priority': case_info['priority'],
                    'assigned_to': case_info.get('assigned_to'),
                    'freelancer_payment_amount': case_info.get('freelancer_payment_amount'),
                    'client_revenue': case_info.get('client_revenue'),
                    'payment_status': case_info.get('payment_status'),
                    'remarks': f'Sample remarks for {case_info["subject"]}',
                }
            )

        self.stdout.write(self.style.SUCCESS(f'\n✓ Created {len(case_data)} sample cases'))

        self.stdout.write(self.style.SUCCESS('\n' + '='*60))
        self.stdout.write(self.style.SUCCESS('Demo users created successfully!'))
        self.stdout.write(self.style.SUCCESS('='*60))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  CEO:        ceo / password123        (Full access)')
        self.stdout.write('  Admin:      admin_user / password123 (Full access)')
        self.stdout.write('  Operations: operations / password123 (No financial access)')
        self.stdout.write('  Freelancer: freelancer / password123 (Limited access)')
        self.stdout.write('\nAll users belong to: Demo Company')
        self.stdout.write(f'Sample cases created: {len(case_data)}')
