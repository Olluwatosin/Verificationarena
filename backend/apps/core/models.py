"""
apps/core/models.py

Base models for VeriFlow.
All models inherit from TimeStampedModel for consistent created_at/updated_at tracking.
"""

import uuid
from django.db import models


class TimeStampedModel(models.Model):
    """
    Abstract base model providing UUID primary key and timestamp fields.
    
    All VeriFlow models should inherit from this to ensure:
    - UUID-based primary keys for security and scalability
    - Automatic created_at and updated_at tracking
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        ordering = ['-created_at']
