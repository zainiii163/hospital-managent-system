"""
Reusable authentication utilities.
"""
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken
from .token_utils import get_client_ip, get_user_agent

User = get_user_model()


def get_user_from_token(request):
    """
    Get user from JWT token in request.
    
    Args:
        request: HTTP request object
        
    Returns:
        User instance or None
    """
    try:
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            access_token = AccessToken(token)
            user_id = access_token['user_id']
            return User.objects.get(id=user_id)
    except Exception:
        pass
    return None


def is_user_authenticated(request):
    """
    Check if user is authenticated via JWT.
    
    Args:
        request: HTTP request object
        
    Returns:
        bool: True if authenticated, False otherwise
    """
    return get_user_from_token(request) is not None


def get_current_user(request):
    """
    Get current authenticated user from request.
    
    Args:
        request: HTTP request object
        
    Returns:
        User instance or None
    """
    if hasattr(request, 'user') and request.user.is_authenticated:
        return request.user
    return get_user_from_token(request)


def sanitize_user_data(user):
    """
    Sanitize user data for safe exposure.
    
    Args:
        user: User instance
        
    Returns:
        dict: Sanitized user data
    """
    return {
        'id': user.id,
        'email': user.email,
        'username': user.username,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'full_name': user.full_name,
        'role': user.role,
        'is_email_verified': user.is_email_verified,
        'profile_picture': user.profile_picture.url if user.profile_picture else None,
    }


def mask_email(email):
    """
    Mask email address for privacy.
    
    Args:
        email: Email address
        
    Returns:
        str: Masked email (e.g., j***@example.com)
    """
    if not email:
        return email
    
    username, domain = email.split('@')
    masked_username = username[0] + '*' * (len(username) - 1)
    return f"{masked_username}@{domain}"


def mask_phone_number(phone_number):
    """
    Mask phone number for privacy.
    
    Args:
        phone_number: Phone number string
        
    Returns:
        str: Masked phone number (e.g., ***-***-1234)
    """
    if not phone_number or len(phone_number) < 4:
        return phone_number
    
    return '*' * (len(phone_number) - 4) + phone_number[-4:]


def generate_random_password(length=12):
    """
    Generate a random secure password.
    
    Args:
        length: Password length (default: 12)
        
    Returns:
        str: Random password
    """
    import secrets
    import string
    
    alphabet = string.ascii_letters + string.digits + string.punctuation
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password


def is_password_strong(password):
    """
    Check if password meets strength requirements.
    
    Args:
        password: Password string
        
    Returns:
        tuple: (bool, list of errors)
    """
    import re
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")
    
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter.")
    
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter.")
    
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one digit.")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character.")
    
    return len(errors) == 0, errors


def get_client_info(request):
    """
    Get comprehensive client information from request.
    
    Args:
        request: HTTP request object
        
    Returns:
        dict: Client information
    """
    return {
        'ip_address': get_client_ip(request),
        'user_agent': get_user_agent(request),
        'referer': request.META.get('HTTP_REFERER', ''),
        'language': request.META.get('HTTP_ACCEPT_LANGUAGE', ''),
        'is_secure': request.is_secure(),
        'method': request.method,
        'path': request.path,
    }


def log_authentication_event(user, action, request, status='success', details=None):
    """
    Log authentication event for audit purposes.
    
    Args:
        user: User instance
        action: Action type
        request: HTTP request object
        status: Event status
        details: Additional details dict
    """
    from .models import AuditLog
    
    AuditLog.objects.create(
        user=user,
        action=action,
        ip_address=get_client_ip(request),
        user_agent=get_user_agent(request),
        status=status,
        details=details or {}
    )


def cleanup_expired_sessions():
    """
    Clean up expired user sessions.
    
    This should be called periodically (e.g., via Celery beat).
    
    Returns:
        int: Number of sessions cleaned up
    """
    from .models import UserSession
    from django.utils import timezone
    
    expired_sessions = UserSession.objects.filter(
        expires_at__lt=timezone.now(),
        is_active=True
    )
    count = expired_sessions.count()
    expired_sessions.update(is_active=False)
    
    return count


def cleanup_old_audit_logs(days=90):
    """
    Clean up old audit logs.
    
    This should be called periodically (e.g., via Celery beat).
    
    Args:
        days: Number of days to retain logs
        
    Returns:
        int: Number of logs cleaned up
    """
    from .models import AuditLog
    from django.utils import timezone
    
    cutoff_date = timezone.now() - timezone.timedelta(days=days)
    old_logs = AuditLog.objects.filter(timestamp__lt=cutoff_date)
    count = old_logs.count()
    old_logs.delete()
    
    return count


def get_user_active_sessions(user):
    """
    Get all active sessions for a user.
    
    Args:
        user: User instance
        
    Returns:
        QuerySet: Active user sessions
    """
    from .models import UserSession
    from django.utils import timezone
    
    return UserSession.objects.filter(
        user=user,
        is_active=True,
        expires_at__gt=timezone.now()
    )


def revoke_all_user_sessions(user, except_current_token=None):
    """
    Revoke all active sessions for a user.
    
    Args:
        user: User instance
        except_current_token: Token to exclude from revocation
        
    Returns:
        int: Number of sessions revoked
    """
    from .models import UserSession
    
    queryset = UserSession.objects.filter(user=user, is_active=True)
    
    if except_current_token:
        queryset = queryset.exclude(session_token=except_current_token)
    
    count = queryset.count()
    queryset.update(is_active=False)
    
    return count


def check_rate_limit(user, action, max_attempts=5, window_minutes=15):
    """
    Check if user has exceeded rate limit for an action.
    
    Args:
        user: User instance
        action: Action type (e.g., 'login', 'password_reset')
        max_attempts: Maximum attempts allowed
        window_minutes: Time window in minutes
        
    Returns:
        tuple: (bool, int remaining attempts, datetime reset_time)
    """
    from .models import AuditLog
    from django.utils import timezone
    from django.core.cache import cache
    
    cache_key = f"rate_limit_{user.id}_{action}"
    attempts = cache.get(cache_key, 0)
    
    if attempts >= max_attempts:
        return False, 0, None
    
    return True, max_attempts - attempts, None


def increment_rate_limit(user, action, window_minutes=15):
    """
    Increment rate limit counter for a user action.
    
    Args:
        user: User instance
        action: Action type
        window_minutes: Time window in minutes
    """
    from django.core.cache import cache
    
    cache_key = f"rate_limit_{user.id}_{action}"
    cache.incr(cache_key)
    cache.expire(cache_key, window_minutes * 60)
