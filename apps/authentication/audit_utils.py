"""
Audit logging utilities for security and compliance tracking.
"""
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import AuditLog
from .token_utils import get_client_ip, get_user_agent

User = get_user_model()


def log_audit(user, action, request=None, details=None, status='success', error_message=''):
    """Create an audit log entry."""
    ip_address = None
    user_agent = ''
    if request is not None:
        ip_address = get_client_ip(request)
        user_agent = get_user_agent(request)
    AuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        action=action,
        ip_address=ip_address,
        user_agent=user_agent,
        details=details or {},
        status=status,
        error_message=error_message,
    )


def log_login_success(user, request):
    """Log successful login and update IP tracking."""
    ip = get_client_ip(request)
    user.last_login_ip = ip
    user.last_login_time = timezone.now()
    user.save(update_fields=['last_login_ip', 'last_login_time'])
    log_audit(user, AuditLog.ActionType.LOGIN, request, {'ip': ip})

    # IP-based alert: new IP from last known
    previous_ips = set(
        AuditLog.objects.filter(
            user=user,
            action=AuditLog.ActionType.LOGIN,
            status='success',
        ).exclude(details__ip=ip).values_list('ip_address', flat=True)[:10]
    )
    if ip and previous_ips and ip not in previous_ips:
        log_audit(
            user,
            AuditLog.ActionType.LOGIN,
            request,
            {'ip': ip, 'alert': 'Login from new IP address'},
            status='warning',
        )


def log_login_failure(email, request):
    """Log failed login attempt."""
    log_audit(
        None,
        AuditLog.ActionType.FAILED_LOGIN,
        request,
        {'email': email},
        status='failed',
    )


def log_patient_record_access(user, request, patient_id, action_type='view'):
    """Log access to patient medical records."""
    log_audit(
        user,
        AuditLog.ActionType.PROFILE_UPDATE,
        request,
        {'patient_id': patient_id, 'record_action': action_type},
    )


def log_ai_service_usage(user, request, service_type, details=None):
    """Log AI service usage."""
    log_audit(
        user,
        AuditLog.ActionType.PROFILE_UPDATE,
        request,
        {'service_type': service_type, 'ai_usage': True, **(details or {})},
    )
