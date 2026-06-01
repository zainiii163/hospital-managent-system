"""
URL configuration for Hospital Management System project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from apps.authentication.frontend_views import (
    LoginView,
    RegisterView,
    LogoutView,
    PasswordResetView,
    VerifyEmailView,
    VerifyTwoFactorLoginView,
    TwoFactorSetupView,
    TwoFactorDisableView,
)

urlpatterns = [
    # Django Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # Public Website Routes (MUST BE FIRST - includes root URL)
    path('', include('apps.website.urls')),
    
    # Authentication Routes (clean URLs: /login/, /register/, etc.)
    path('login/', LoginView.as_view(), name='login'),
    path('register/', RegisterView.as_view(), name='register'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('forgot-password/', PasswordResetView.as_view(), name='password_reset'),
    path('verify-email/<str:token>/', VerifyEmailView.as_view(), name='verify_email_frontend'),
    path('two-factor/verify/', VerifyTwoFactorLoginView.as_view(), name='verify_2fa'),
    path('two-factor/setup/', TwoFactorSetupView.as_view(), name='setup_2fa'),
    path('two-factor/disable/', TwoFactorDisableView.as_view(), name='disable_2fa'),
    
    # Patient Portal Routes
    path('patient/', include('apps.patients.urls', namespace='patient_portal')),
    
    # Doctor Portal Routes
    path('doctor/', include('apps.doctors.urls', namespace='doctor_portal')),
    
    # Admin Dashboard Routes
    path('admin-dashboard/', include('apps.dashboard.urls')),
    
    # Pharmacy & Laboratory Portals (frontend)
    path('pharmacy/', include(('apps.pharmacy.urls', 'pharmacy_portal'), namespace='pharmacy_portal')),
    path('laboratory/', include(('apps.laboratory.urls', 'laboratory_portal'), namespace='laboratory_portal')),
    
    # AI Modules Routes (frontend)
    path('ai/', include(('apps.ai_services.urls', 'ai_portal'), namespace='ai_portal')),
    
    # API Routes (namespaced under /api/)
    path('api/auth/', include('apps.authentication.urls')),
    path('api/patients/', include('apps.patients.urls', namespace='patients_api')),
    path('api/doctors/', include('apps.doctors.urls', namespace='doctors_api')),
    path('api/appointments/', include('apps.appointments.urls')),
    path('api/pharmacy/', include('apps.pharmacy.urls')),
    path('api/laboratory/', include('apps.laboratory.urls')),
    path('api/billing/', include('apps.billing.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/notifications/', include('apps.notifications.urls')),
    path('api/ai-services/', include(('apps.ai_services.urls', 'ai_api'), namespace='ai_api')),
]

# Serve media files in development
if settings.DEBUG:
    import debug_toolbar
    urlpatterns += [
        path('__debug__/', include(debug_toolbar.urls)),
    ]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
