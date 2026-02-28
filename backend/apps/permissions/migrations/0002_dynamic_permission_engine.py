from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('permissions', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='usercompanypermission',
            name='role',
            field=models.CharField(
                choices=[
                    ('CEO', 'Chief Executive Officer'),
                    ('ADMIN', 'Administrator'),
                    ('MANAGER', 'Manager'),
                    ('AGENT', 'Agent'),
                    ('VIEWER', 'Viewer'),
                ],
                max_length=50,
            ),
        ),
        migrations.RenameField(
            model_name='usercompanypermission',
            old_name='can_assign_cases',
            new_name='can_assign_case',
        ),
        migrations.RenameField(
            model_name='usercompanypermission',
            old_name='can_export_data',
            new_name='can_export_financial',
        ),
        migrations.RenameField(
            model_name='usercompanypermission',
            old_name='can_view_reports',
            new_name='can_generate_report',
        ),
        migrations.RemoveField(
            model_name='usercompanypermission',
            name='can_create_cases',
        ),
        migrations.RemoveField(
            model_name='usercompanypermission',
            name='can_delete_cases',
        ),
        migrations.RemoveField(
            model_name='usercompanypermission',
            name='can_edit_cases',
        ),
        migrations.RemoveField(
            model_name='usercompanypermission',
            name='can_manage_users',
        ),
        migrations.AddField(
            model_name='usercompanypermission',
            name='can_approve_submission',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='usercompanypermission',
            name='can_mark_paid',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='usercompanypermission',
            name='can_reopen_case',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='usercompanypermission',
            name='can_set_payment',
            field=models.BooleanField(default=False),
        ),
    ]
