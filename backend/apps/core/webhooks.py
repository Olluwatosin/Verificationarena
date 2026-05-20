"""
apps/core/webhooks.py

Webhook delivery system for VeriFlow.
Dispatches events to external client systems asynchronously.
"""

import json
import hmac
import hashlib
import requests
from celery import shared_task
from django.utils import timezone
import logging

from apps.core.models import WebhookConfig, WebhookLog

logger = logging.getLogger(__name__)


def generate_signature(payload_str, secret_key):
    """Generate HMAC SHA256 signature for the payload."""
    if not secret_key:
        return ""
    return hmac.new(
        secret_key.encode('utf-8'),
        payload_str.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()


@shared_task(
    name='apps.core.webhooks.dispatch_webhook',
    bind=True,
    max_retries=5,
    default_retry_delay=60
)
def dispatch_webhook(self, company_id, event_type, payload):
    """
    Asynchronously sends a webhook payload to all active configurations for a company.
    """
    configs = WebhookConfig.objects.filter(
        company_id=company_id,
        is_active=True,
        events__contains=[event_type]
    )
    
    payload_str = json.dumps(payload)
    
    for config in configs:
        signature = generate_signature(payload_str, config.secret_key)
        
        headers = {
            'Content-Type': 'application/json',
            'X-VeriFlow-Event': event_type,
            'X-VeriFlow-Signature': signature,
            'User-Agent': 'VeriFlow-Webhook-Dispatcher/1.0'
        }
        
        try:
            response = requests.post(
                config.url,
                data=payload_str,
                headers=headers,
                timeout=10
            )
            
            WebhookLog.objects.create(
                company_id=company_id,
                webhook_config=config,
                event_type=event_type,
                payload=payload,
                status_code=response.status_code,
                response_body=response.text[:1000],
                is_success=200 <= response.status_code < 300
            )
            
            if not (200 <= response.status_code < 300):
                logger.warning(f"Webhook delivery failed for {config.url} with status {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error delivering webhook to {config.url}: {str(e)}")
            
            WebhookLog.objects.create(
                company_id=company_id,
                webhook_config=config,
                event_type=event_type,
                payload=payload,
                response_body=str(e),
                is_success=False
            )
            
            # Retry on network errors
            try:
                self.retry(exc=e)
            except self.MaxRetriesExceededError:
                logger.error(f"Max retries exceeded for webhook delivery to {config.url}")


def trigger_webhook(company_id, event_type, payload):
    """
    Helper function to trigger a webhook dispatch task.
    """
    dispatch_webhook.delay(str(company_id), event_type, payload)
