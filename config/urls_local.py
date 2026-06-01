"""
Local URL configuration for authentication testing only.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from apps.billing.views import BillingDashboardView

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Root path - redirect to billing dashboard
    path('', BillingDashboardView.as_view()),
    
    # Billing
    path('billing/', include('apps.billing.urls')),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # API Routes
    path('api/auth/', include('apps.authentication.urls')),
    
    # Authentication Pages (frontend)
    path('auth/login/', TemplateView.as_view(template_name='authentication/login.html')),
    path('auth/register/', TemplateView.as_view(template_name='authentication/register.html')),
    path('auth/password-reset/', TemplateView.as_view(template_name='authentication/password_reset.html')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
