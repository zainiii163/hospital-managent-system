from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.views.generic import TemplateView
from .views import (
    RegisterView as APIRegisterView,
    LoginView as APILoginView,
    LogoutView as APILogoutView,
    TokenRefreshView,
    PasswordChangeView,
    PasswordResetRequestView,
    PasswordResetConfirmView,
    EmailVerificationView as APIEmailVerificationView,
    ResendVerificationEmailView,
    UserProfileView,
    UserViewSet,
    UserSessionViewSet,
    UserDeviceViewSet,
    AuditLogViewSet
)
from .frontend_views import (
    LoginView as FrontendLoginView,
    RegisterView as FrontendRegisterView,
    LogoutView as FrontendLogoutView,
    PasswordResetView,
    VerifyEmailView
)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'sessions', UserSessionViewSet, basename='session')
router.register(r'devices', UserDeviceViewSet, basename='device')
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')

urlpatterns = [
    # Frontend Authentication endpoints
    path('login/', FrontendLoginView.as_view(), name='login'),
    path('register/', FrontendRegisterView.as_view(), name='register'),
    path('logout/', FrontendLogoutView.as_view(), name='logout'),
    path('password-reset/', PasswordResetView.as_view(), name='password_reset'),
    path('verify-email/<str:token>/', VerifyEmailView.as_view(), name='verify_email_frontend'),
    
    # API Authentication endpoints
    path('api/register/', APIRegisterView.as_view(), name='api_register'),
    path('api/login/', APILoginView.as_view(), name='api_login'),
    path('api/logout/', APILogoutView.as_view(), name='api_logout'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Password management API
    path('api/password/change/', PasswordChangeView.as_view(), name='password_change'),
    path('api/password/reset/', PasswordResetRequestView.as_view(), name='password_reset_request'),
    path('api/password/reset/confirm/<str:token>/', PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    
    # Email verification API
    path('api/verify-email/<str:token>/', APIEmailVerificationView.as_view(), name='verify_email'),
    path('api/verify-email/resend/', ResendVerificationEmailView.as_view(), name='resend_verification_email'),
    
    # Profile
    path('profile/', UserProfileView.as_view(), name='profile'),
    
    # API Viewsets
    path('api/', include(router.urls)),
]
