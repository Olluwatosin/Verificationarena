# Generated manually for FinancialSummary cache model

import uuid

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('companies', '0002_requestingorganization'),
        ('financial', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='FinancialSummary',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('year', models.PositiveIntegerField(db_index=True)),
                ('month', models.PositiveSmallIntegerField(db_index=True)),
                ('transaction_count', models.PositiveIntegerField(default=0)),
                ('total_amount', models.DecimalField(decimal_places=2, default=0, max_digits=14)),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='financial_summaries', to='companies.company')),
            ],
            options={
                'verbose_name_plural': 'Financial Summaries',
                'indexes': [
                    models.Index(fields=['company', 'year', 'month'], name='financial_c_company_9f3855_idx'),
                    models.Index(fields=['year', 'month'], name='financial_y_year_5fd584_idx'),
                ],
                'unique_together': {('company', 'year', 'month')},
            },
        ),
    ]
