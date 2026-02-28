"""
config/urls.py

Main URL configuration for VeriFlow.
All API routes are versioned and prefixed with /api/v1/
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API v1 routes
    path('api/v1/', include([
        path('auth/', include('apps.users.urls')),
        path('companies/', include('apps.companies.urls')),
        path('permissions/', include('apps.permissions.urls')),
        path('verification/', include('apps.verification.urls')),
        path('cases/', include('apps.cases.urls')),
        path('assignments/', include('apps.assignments.urls')),
        path('financial/', include('apps.financial.urls')),
        path('documents/', include('apps.documents.urls')),
        path('audit/', include('apps.audit.urls')),
        path('reports/', include('apps.reports.urls')),
        path('notifications/', include('apps.notifications.urls')),
        path('health/', include('apps.core.urls')),
    ])),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
