"""
Authentication middleware for session tracking, device management, and RBAC enforcement.
"""
import json
import secrets

from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone

from .models import UserSession, UserDevice
from .redirects import get_dashboard_url_for_user
from .role_access import (
    is_public_path,
    is_api_public_path,
    get_allowed_roles_for_api,
    get_allowed_roles_for_frontend,
    user_has_access,
)
from .token_utils import get_client_ip, get_user_agent, parse_user_agent

User = get_user_model()


class AuthenticationMiddleware:
    """
    Middleware to track user sessions and manage devices.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.user.is_authenticated:
            # Update session activity
            self._update_session_activity(request)
            
            # Update device information
            self._update_device_info(request)
        
        response = self.get_response(request)
        return response
    
    def _update_session_activity(self, request):
        """
        Update the last activity timestamp for the current session.
        """
        try:
            session_token = request.META.get('HTTP_AUTHORIZATION', '').replace('Bearer ', '')
            if session_token:
                session = UserSession.objects.filter(
                    user=request.user,
                    session_token=session_token,
                    is_active=True
                ).first()
                
                if session:
                    # Check if session is expired
                    if session.is_expired():
                        session.is_active = False
                        session.save(update_fields=['is_active'])
                    else:
                        session.last_activity = timezone.now()
                        session.save(update_fields=['last_activity'])
        except Exception:
            pass
    
    def _update_device_info(self, request):
        """
        Update device information for the user.
        """
        try:
            user_agent = get_user_agent(request)
            device_info = parse_user_agent(user_agent)
            
            # Get or create device
            device_id = self._get_device_id(request)
            device, created = UserDevice.objects.get_or_create(
                user=request.user,
                device_id=device_id,
                defaults={
                    'device_name': f"{device_info['browser']} on {device_info['os']}",
                    'device_type': device_info['device_type'],
                    'browser': device_info['browser'],
                    'os': device_info['os']
                }
            )
            
            if not created:
                device.last_used = timezone.now()
                device.save(update_fields=['last_used'])
        except Exception:
            pass
    
    def _get_device_id(self, request):
        """
        Generate or retrieve device ID from request.
        """
        # Try to get device ID from cookie
        device_id = request.COOKIES.get('device_id')
        
        if not device_id:
            # Generate new device ID
            device_id = secrets.token_hex(16)
        
        return device_id


class RoleBasedAccessMiddleware:
    """
    Enforce role-based access on API and dashboard routes.
    Blocks unauthorized access even when URLs are manually entered.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        if is_public_path(path):
            return self.get_response(request)

        if path.startswith('/api/'):
            if is_api_public_path(path):
                return self.get_response(request)
            # Only enforce role restrictions for authenticated users.
            # Unauthenticated access is handled by DRF permission classes (401).
            if request.user.is_authenticated:
                if not user_has_access(request.user, path, get_allowed_roles_for_api):
                    return JsonResponse(
                        {'detail': 'You do not have permission to access this resource.'},
                        status=403,
                    )
            return self.get_response(request)

        protected_prefixes = (
            '/admin-dashboard/', '/doctor/', '/patient/', '/pharmacy/',
            '/laboratory/', '/ai/',
        )
        if any(path.startswith(p) for p in protected_prefixes):
            if not request.user.is_authenticated:
                return redirect('/login/')
            allowed = get_allowed_roles_for_frontend(path)
            if allowed is not None and request.user.role != User.UserRole.ADMIN:
                if request.user.role not in allowed:
                    return redirect(get_dashboard_url_for_user(request.user))

        return self.get_response(request)
