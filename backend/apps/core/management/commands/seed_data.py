"""
apps/core/management/commands/seed_data.py

Management command to seed development database with test data.
Usage: python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.companies.models import Company, RequestingOrganization
from apps.verification.models import VerificationType, IssuingAuthority
from apps.permissions.models import UserCompanyPermission
from faker import Faker

User = get_user_model()
fake = Faker()


class Command(BaseCommand):
    """
    Seeds the database with test companies, users, and reference data.
    
    Creates:
    - Verification types
    - Issuing authorities
    - 3 test companies
    - 1 superadmin user
    - 2 regular users per company
    - Requesting organizations
    - User permissions
    
    Idempotent: Safe to run multiple times.
    """
    help = 'Seeds database with test data for development'
    
    def handle(self, *args, **options):
        """
        Executes the seed data command.
        
        Args:
            *args: Command arguments
            **options: Command options
            
        Returns:
            None: Outputs success message to stdout
        """
        self.stdout.write('🌱 Seeding database...')
        
        # Seed verification types
        self._seed_verification_types()
        
        # Seed issuing authorities
        self._seed_issuing_authorities()
        
        # Create superadmin
        self._create_superadmin()
        
        # Create test companies with users
        self._create_companies_and_users()
        
        self.stdout.write(self.style.SUCCESS('\n✅ Database seeded successfully!'))
        self.stdout.write('\nTest credentials:')
        self.stdout.write('  Superadmin: admin / admin123')
        self.stdout.write('  Company users: user1_1, user1_2, user2_1, user2_2, user3_1, user3_2 / password123')
    
    def _seed_verification_types(self):
        """Seed default verification types."""
        verification_types = [
            {
                'name': 'Employment Verification',
                'code': 'EMPLOYMENT',
                'description': 'Verify employment history and job titles',
                'default_sla_hours': 72
            },
            {
                'name': 'Education Verification',
                'code': 'EDUCATION',
                'description': 'Verify educational qualifications and degrees',
                'default_sla_hours': 120
            },
            {
                'name': 'Criminal Record Check',
                'code': 'CRIMINAL',
                'description': 'Check for criminal records and background',
                'default_sla_hours': 168
            },
            {
                'name': 'Reference Check',
                'code': 'REFERENCE',
                'description': 'Contact and verify professional references',
                'default_sla_hours': 48
            },
            {
                'name': 'Identity Verification',
                'code': 'IDENTITY',
                'description': 'Verify identity documents and credentials',
                'default_sla_hours': 24
            },
            {
                'name': 'Professional License Verification',
                'code': 'LICENSE',
                'description': 'Verify professional licenses and certifications',
                'default_sla_hours': 96
            },
        ]
        
        for vt_data in verification_types:
            vt, created = VerificationType.objects.get_or_create(
                code=vt_data['code'],
                defaults=vt_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created verification type: {vt.name}'))
    
    def _seed_issuing_authorities(self):
        """Seed default issuing authorities."""
        authorities = [
            {
                'name': 'University of Lagos',
                'code': 'UNILAG',
                'authority_type': 'EDUCATIONAL',
                'country': 'Nigeria',
                'contact_email': 'registrar@unilag.edu.ng',
                'website': 'https://unilag.edu.ng'
            },
            {
                'name': 'National Youth Service Corps',
                'code': 'NYSC',
                'authority_type': 'GOVERNMENT',
                'country': 'Nigeria',
                'contact_email': 'info@nysc.gov.ng',
                'website': 'https://nysc.gov.ng'
            },
            {
                'name': 'Nigerian Police Force',
                'code': 'NPF',
                'authority_type': 'GOVERNMENT',
                'country': 'Nigeria',
                'contact_email': 'info@npf.gov.ng',
                'website': 'https://npf.gov.ng'
            },
            {
                'name': 'Medical and Dental Council of Nigeria',
                'code': 'MDCN',
                'authority_type': 'PROFESSIONAL',
                'country': 'Nigeria',
                'contact_email': 'info@mdcn.gov.ng',
                'website': 'https://mdcn.gov.ng'
            },
        ]
        
        for auth_data in authorities:
            auth, created = IssuingAuthority.objects.get_or_create(
                code=auth_data['code'],
                defaults=auth_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created issuing authority: {auth.name}'))
    
    def _create_superadmin(self):
        """Create superadmin user."""
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@veriflow.com',
                password='admin123',
                first_name='Super',
                last_name='Admin'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created superadmin (admin/admin123)'))
    
    def _create_companies_and_users(self):
        """Create test companies with users and permissions."""
        for i in range(3):
            company_name = f'Test Company {i+1}'
            company_slug = f'test-company-{i+1}'
            
            # Create or get company
            company, created = Company.objects.get_or_create(
                slug=company_slug,
                defaults={
                    'name': company_name,
                    'email': f'contact@testcompany{i+1}.com',
                    'phone': '08012345678',
                    'address': fake.address(),
                    'is_active': True
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'\n✓ Created {company_name}'))
                
                # Create requesting organizations for this company
                for j in range(2):
                    org, org_created = RequestingOrganization.objects.get_or_create(
                        company=company,
                        code=f'ORG{i+1}{j+1}',
                        defaults={
                            'name': f'{company_name} - Department {j+1}',
                            'contact_person': fake.name(),
                            'email': f'dept{j+1}@testcompany{i+1}.com',
                            'phone': '08012345678',
                            'is_active': True
                        }
                    )
                    if org_created:
                        self.stdout.write(f'    ✓ Created requesting org: {org.name}')
                
                # Create users for each company
                for j in range(2):
                    username = f'user{i+1}_{j+1}'
                    if not User.objects.filter(username=username).exists():
                        user = User.objects.create_user(
                            username=username,
                            email=f'{username}@testcompany{i+1}.com',
                            password='password123',
                            first_name=fake.first_name(),
                            last_name=fake.last_name(),
                            company=company,
                            phone='08012345678'
                        )
                        
                        # Create permissions for user
                        role = 'ADMIN' if j == 0 else 'AGENT'
                        is_admin = (role == 'ADMIN')
                        UserCompanyPermission.objects.create(
                            user=user,
                            company=company,
                            role=role,
                            can_create_case=True,
                            can_claim_case=True,
                            can_assign_case=is_admin,
                            can_approve_submission=is_admin,
                            can_complete_case=is_admin,
                            can_deliver_case=is_admin,
                            can_view_financial=is_admin,
                            can_set_payment=is_admin,
                            can_mark_paid=is_admin,
                            can_export_financial=is_admin,
                            can_generate_report=True,
                            can_view_documents=True,
                            can_upload_documents=True,
                            can_manage_users=is_admin,
                            can_manage_permissions=is_admin,
                            can_view_audit=is_admin,
                            is_active=True
                        )
                        
                        self.stdout.write(self.style.SUCCESS(
                            f'  ✓ Created user {username} ({role}) (password: password123)'
                        ))
