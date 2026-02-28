"""
config/celery.py

Celery configuration for VeriFlow.
Handles async task processing for notifications, SLA monitoring, and report generation.
"""

import os
from celery import Celery
from decouple import config

os.environ.setdefault('DJANGO_SETTINGS_MODULE', config('DJANGO_SETTINGS_MODULE', default='config.settings.dev'))

app = Celery('veriflow')

app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks in all installed apps
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """
    Debug task for testing Celery connectivity.
    
    Args:
        self: Celery task instance
        
    Returns:
        None
    """
    print(f'Request: {self.request!r}')
