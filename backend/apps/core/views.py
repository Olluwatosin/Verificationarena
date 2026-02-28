"""
apps/core/views.py

Core views for VeriFlow.
Provides health check endpoint for Docker and monitoring.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.db import connection


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check endpoint for monitoring and Docker healthcheck.
    
    Verifies:
    - Django application is running
    - Database connection is active
    
    Args:
        request: Django request object
        
    Returns:
        Response: JSON with status and database connectivity
    """
    try:
        connection.ensure_connection()
        db_status = 'connected'
    except Exception:
        db_status = 'disconnected'
    
    return Response({
        'status': 'healthy',
        'database': db_status,
    })
