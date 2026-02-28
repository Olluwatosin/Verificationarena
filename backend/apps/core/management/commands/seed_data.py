"""
apps/core/management/commands/seed_data.py

Management command to seed development database with test data.
Usage: python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.companies.models import Company
from faker import Faker

User = get_user_model()
fake = Faker()


class Command(BaseCommand):
    """
    Seeds the database with test companies and users for development.
    
    Creates:
    - 3 test companies
    - 1 superadmin user
    - 2 regular users per company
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
        self.stdout.write('Seeding database...')
        
        # Create superadmin
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@veriflow.com',
                password='admin123',
                first_name='Super',
                last_name='Admin'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created superadmin (admin/admin123)'))
        
        # Create test companies
        companies = []
        for i in range(3):
            company_name = f'Test Company {i+1}'
            if not Company.objects.filter(slug=f'test-company-{i+1}').exists():
                company = Company.objects.create(
                    name=company_name,
                    slug=f'test-company-{i+1}',
                    email=f'contact@testcompany{i+1}.com',
                    phone=fake.phone_number(),
                    address=fake.address(),
                    is_active=True
                )
                companies.append(company)
                self.stdout.write(self.style.SUCCESS(f'✓ Created {company_name}'))
                
                # Create users for each company
                for j in range(2):
                    username = f'user{i+1}_{j+1}'
                    if not User.objects.filter(username=username).exists():
                        User.objects.create_user(
                            username=username,
                            email=f'{username}@testcompany{i+1}.com',
                            password='password123',
                            first_name=fake.first_name(),
                            last_name=fake.last_name(),
                            company=company,
                            phone=fake.phone_number()
                        )
                        self.stdout.write(self.style.SUCCESS(f'  ✓ Created user {username} (password: password123)'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Database seeded successfully!'))
        self.stdout.write('\nTest credentials:')
        self.stdout.write('  Superadmin: admin / admin123')
        self.stdout.write('  Company users: user1_1, user1_2, user2_1, user2_2, user3_1, user3_2 / password123')
