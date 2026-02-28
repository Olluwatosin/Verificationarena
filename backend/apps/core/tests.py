"""
apps/core/tests.py

Tests for core app functionality.
"""

import pytest
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class HealthCheckTestCase(TestCase):
    """
    Tests for health check endpoint.
    """
    
    def test_health_check_returns_200(self):
        """
        Test that health check endpoint returns 200 status.
        """
        from django.test import Client
        client = Client()
        response = client.get('/api/v1/health/')
        assert response.status_code == 200
    
    def test_health_check_returns_json(self):
        """
        Test that health check returns JSON response.
        """
        from django.test import Client
        client = Client()
        response = client.get('/api/v1/health/')
        assert response['Content-Type'] == 'application/json'
        data = response.json()
        assert 'status' in data
        assert data['status'] == 'healthy'
