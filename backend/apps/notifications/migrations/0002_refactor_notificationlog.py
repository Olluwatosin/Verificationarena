from django.db import migrations, models


def set_is_read_from_read_at(apps, schema_editor):
    NotificationLog = apps.get_model('notifications', 'NotificationLog')
    NotificationLog.objects.filter(read_at__isnull=False).update(is_read=True)


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0001_initial'),
    ]

    operations = [
        migrations.RenameField(
            model_name='notificationlog',
            old_name='subject',
            new_name='title',
        ),
        migrations.AddField(
            model_name='notificationlog',
            name='is_read',
            field=models.BooleanField(db_index=True, default=False),
        ),
        migrations.RunPython(set_is_read_from_read_at, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='notificationlog',
            name='notification_type',
            field=models.CharField(
                choices=[
                    ('case_assigned', 'Case Assigned'),
                    ('case_status_changed', 'Case Status Changed'),
                    ('sla_breach', 'SLA Breach'),
                    ('sla_warning', 'SLA Warning'),
                    ('payment_marked_paid', 'Payment Marked Paid'),
                    ('permission_changed', 'Permission Changed'),
                    ('report_ready', 'Report Ready'),
                ],
                db_index=True,
                max_length=50,
            ),
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='recipient_email',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='recipient_phone',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='status',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='sent_at',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='delivered_at',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='read_at',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='related_case',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='error_message',
        ),
        migrations.RemoveField(
            model_name='notificationlog',
            name='retry_count',
        ),
        migrations.AddIndex(
            model_name='notificationlog',
            index=models.Index(fields=['recipient', 'is_read', 'created_at'], name='notificatio_recipie_b7ddf9_idx'),
        ),
        migrations.AddIndex(
            model_name='notificationlog',
            index=models.Index(fields=['notification_type', 'created_at'], name='notificatio_notific_f4ac4c_idx'),
        ),
    ]
