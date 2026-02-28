import json

from django.db import migrations


def seed_periodic_tasks(apps, schema_editor):
    CrontabSchedule = apps.get_model('django_celery_beat', 'CrontabSchedule')
    PeriodicTask = apps.get_model('django_celery_beat', 'PeriodicTask')

    sla_schedule, _ = CrontabSchedule.objects.get_or_create(
        minute='*/15',
        hour='*',
        day_of_week='*',
        day_of_month='*',
        month_of_year='*',
        timezone='Africa/Lagos',
    )

    PeriodicTask.objects.update_or_create(
        name='check_sla_deadlines',
        defaults={
            'task': 'apps.cases.tasks.check_sla_deadlines',
            'crontab': sla_schedule,
            'enabled': True,
            'kwargs': json.dumps({}),
            'queue': 'sla',
            'routing_key': 'sla.check_deadlines',
        },
    )

    financial_schedule, _ = CrontabSchedule.objects.get_or_create(
        minute='0',
        hour='0',
        day_of_week='*',
        day_of_month='*',
        month_of_year='*',
        timezone='Africa/Lagos',
    )

    PeriodicTask.objects.update_or_create(
        name='aggregate_financial_data',
        defaults={
            'task': 'apps.financial.tasks.aggregate_financial_data',
            'crontab': financial_schedule,
            'enabled': True,
            'kwargs': json.dumps({}),
            'queue': 'financials',
            'routing_key': 'financials.aggregate',
        },
    )


def remove_periodic_tasks(apps, schema_editor):
    PeriodicTask = apps.get_model('django_celery_beat', 'PeriodicTask')
    PeriodicTask.objects.filter(
        name__in=['check_sla_deadlines', 'aggregate_financial_data']
    ).delete()


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('django_celery_beat', '0018_improve_crontab_helptext'),
    ]

    operations = [
        migrations.RunPython(seed_periodic_tasks, remove_periodic_tasks),
    ]
