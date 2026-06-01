"""
Authentication services for handling login, register, password reset, and email verification.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from .models import UserProfile, UserSession, UserDevice, AuditLog
from .token_utils import TokenManager, get_client_ip, get_user_agent, parse_user_agent
import secrets

User = get_user_model()


class AuthenticationService:
    """
    Service for handling authentication operations.
    """
    
    @staticmethod
    def register_user(data, request=None):
        """
        Register a new user.
        
        Args:
            data: Dictionary containing user registration data
            request: HTTP request object
            
        Returns:
            tuple: (user, tokens)
        """
        # Create user
        user = User.objects.create_user(
            username=data['username'],
            email=data['email'].lower(),
            first_name=data['first_name'],
            last_name=data['last_name'],
            phone_number=data.get('phone_number', ''),
            role=data.get('role', User.UserRole.PATIENT),
            password=data['password']
        )
        
        # Create user profile
        UserProfile.objects.create(user=user)
        
        # Generate email verification token
        token = user.generate_email_verification_token()
        
        # Send verification email
        if request:
            AuthenticationService.send_verification_email(user, token, request)
        
        # Log the registration
        ip_address = get_client_ip(request) if request else None
        user_agent = get_user_agent(request) if request else ''
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.EMAIL_VERIFICATION,
            ip_address=ip_address,
            user_agent=user_agent,
            status='success',
            details={'email': user.email}
        )
        
        # Generate tokens
        tokens = TokenManager.generate_tokens(user)
        
        return user, tokens
    
    @staticmethod
    def login_user(email, password, request):
        """
        Authenticate and login a user.
        
        Args:
            email: User email
            password: User password
            request: HTTP request object
            
        Returns:
            tuple: (user, tokens, session)
            
        Raises:
            ValueError: If authentication fails
        """
        try:
            user = User.objects.get(email=email.lower())
        except User.DoesNotExist:
            # Log failed login attempt
            ip_address = get_client_ip(request)
            user_agent = get_user_agent(request)
            AuditLog.objects.create(
                user=None,
                action=AuditLog.ActionType.FAILED_LOGIN,
                ip_address=ip_address,
                user_agent=user_agent,
                status='failed',
                error_message='User not found',
                details={'email': email}
            )
            raise ValueError("Invalid email or password.")
        
        # Check if account is locked
        if user.is_account_locked():
            raise ValueError("Account is temporarily locked due to multiple failed login attempts. Please try again later.")
        
        # Verify password
        if not user.check_password(password):
            user.increment_failed_attempts()
            
            # Log failed login
            ip_address = get_client_ip(request)
            user_agent = get_user_agent(request)
            AuditLog.objects.create(
                user=user,
                action=AuditLog.ActionType.FAILED_LOGIN,
                ip_address=ip_address,
                user_agent=user_agent,
                status='failed',
                error_message='Invalid password',
                details={'failed_attempts': user.failed_login_attempts}
            )
            
            remaining_attempts = 5 - user.failed_login_attempts
            if remaining_attempts > 0:
                raise ValueError(f"Invalid email or password. {remaining_attempts} attempts remaining.")
            else:
                raise ValueError("Account has been locked due to multiple failed login attempts.")
        
        # Reset failed attempts on successful login
        user.reset_failed_attempts()
        
        # Update last login info
        ip_address = get_client_ip(request)
        user.last_login_ip = ip_address
        user.last_login_time = timezone.now()
        user.save(update_fields=['last_login_ip', 'last_login_time'])
        
        # Parse user agent
        user_agent = get_user_agent(request)
        device_info = parse_user_agent(user_agent)
        
        # Create or update device
        device_id = secrets.token_hex(16)
        device, created = UserDevice.objects.get_or_create(
            user=user,
            device_type=device_info['device_type'],
            browser=device_info['browser'],
            os=device_info['os'],
            defaults={
                'device_id': device_id,
                'device_name': f"{device_info['browser']} on {device_info['os']}"
            }
        )
        if not created:
            device.last_used = timezone.now()
            device.save(update_fields=['last_used'])
        
        # Create session
        session_token = secrets.token_urlsafe(32)
        session = UserSession.objects.create(
            user=user,
            session_token=session_token,
            ip_address=ip_address,
            user_agent=user_agent,
            device_type=device_info['device_type'],
            browser=device_info['browser'],
            os=device_info['os'],
            expires_at=timezone.now() + timezone.timedelta(days=7)
        )
        
        # Generate tokens
        tokens = TokenManager.generate_tokens(user)

        # Establish Django session for browser-based dashboards
        from django.contrib.auth import login as django_login
        django_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        
        # Log successful login
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.LOGIN,
            ip_address=ip_address,
            user_agent=user_agent,
            status='success',
            details={
                'device_type': device_info['device_type'],
                'browser': device_info['browser']
            }
        )
        
        return user, tokens, session
    
    @staticmethod
    def logout_user(user, refresh_token, request=None):
        """
        Logout a user by blacklisting the refresh token.
        
        Args:
            user: User instance
            refresh_token: Refresh token to blacklist
            request: HTTP request object
        """
        # Blacklist the refresh token
        TokenManager.blacklist_token(refresh_token)
        
        # Deactivate session
        if request:
            session_token = request.META.get('HTTP_AUTHORIZATION', '').replace('Bearer ', '')
            UserSession.objects.filter(
                user=user,
                session_token=session_token
            ).update(is_active=False)
        
        # Log logout
        ip_address = get_client_ip(request) if request else None
        user_agent = get_user_agent(request) if request else ''
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.LOGOUT,
            ip_address=ip_address,
            user_agent=user_agent,
            status='success'
        )
    
    @staticmethod
    def change_password(user, old_password, new_password, request=None):
        """
        Change user password.
        
        Args:
            user: User instance
            old_password: Current password
            new_password: New password
            request: HTTP request object
            
        Raises:
            ValueError: If old password is invalid
        """
        if not user.check_password(old_password):
            raise ValueError("Old password is incorrect.")
        
        # Validate new password
        validate_password(new_password, user)
        
        # Change password
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.save(update_fields=['password', 'password_changed_at'])
        
        # Log password change
        ip_address = get_client_ip(request) if request else None
        user_agent = get_user_agent(request) if request else ''
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.PASSWORD_CHANGE,
            ip_address=ip_address,
            user_agent=user_agent,
            status='success'
        )
    
    @staticmethod
    def request_password_reset(email, request):
        """
        Request a password reset.
        
        Args:
            email: User email
            request: HTTP request object
            
        Raises:
            ValueError: If user not found
        """
        try:
            user = User.objects.get(email=email.lower())
        except User.DoesNotExist:
            # Don't reveal if user exists or not for security
            return
        
        # Generate password reset token
        token = user.generate_password_reset_token()
        
        # Send password reset email
        AuthenticationService.send_password_reset_email(user, token, request)
        
        # Log password reset request
        ip_address = get_client_ip(request)
        user_agent = get_user_agent(request)
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.PASSWORD_RESET,
            ip_address=ip_address,
            user_agent=user_agent,
            status='success',
            details={'email': user.email}
        )
    
    @staticmethod
    def confirm_password_reset(token, new_password):
        """
        Confirm password reset with token.
        
        Args:
            token: Password reset token
            new_password: New password
            
        Raises:
            ValueError: If token is invalid or expired
        """
        try:
            user = User.objects.get(password_reset_token=token)
        except User.DoesNotExist:
            raise ValueError("Invalid or expired token.")
        
        # Check if token is expired
        if user.password_reset_token_expires and user.password_reset_token_expires < timezone.now():
            user.password_reset_token = ''
            user.password_reset_token_expires = None
            user.save(update_fields=['password_reset_token', 'password_reset_token_expires'])
            raise ValueError("Token has expired. Please request a new password reset.")
        
        # Validate new password
        validate_password(new_password, user)
        
        # Change password
        user.set_password(new_password)
        user.password_changed_at = timezone.now()
        user.password_reset_token = ''
        user.password_reset_token_expires = None
        user.failed_login_attempts = 0
        user.is_locked = False
        user.locked_until = None
        user.save(update_fields=['password', 'password_changed_at', 'password_reset_token',
                              'password_reset_token_expires', 'failed_login_attempts', 'is_locked', 'locked_until'])
        
        # Log password reset
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.PASSWORD_RESET,
            status='success',
            details={'email': user.email}
        )
    
    @staticmethod
    def verify_email(token):
        """
        Verify user email with token.
        
        Args:
            token: Email verification token
            
        Raises:
            ValueError: If token is invalid or expired
        """
        try:
            user = User.objects.get(email_verification_token=token)
        except User.DoesNotExist:
            raise ValueError("Invalid or expired token.")
        
        # Check if token is expired
        if user.email_verification_token_expires and user.email_verification_token_expires < timezone.now():
            user.email_verification_token = ''
            user.email_verification_token_expires = None
            user.save(update_fields=['email_verification_token', 'email_verification_token_expires'])
            raise ValueError("Token has expired. Please request a new verification email.")
        
        # Verify email
        user.is_email_verified = True
        user.email_verification_token = ''
        user.email_verification_token_expires = None
        user.save(update_fields=['is_email_verified', 'email_verification_token', 'email_verification_token_expires'])
        
        # Log email verification
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.EMAIL_VERIFICATION,
            status='success',
            details={'email': user.email}
        )
    
    @staticmethod
    def resend_verification_email(user, request):
        """
        Resend email verification.
        
        Args:
            user: User instance
            request: HTTP request object
        """
        if user.is_email_verified:
            raise ValueError("Email is already verified.")
        
        # Generate new token
        token = user.generate_email_verification_token()
        
        # Send verification email
        AuthenticationService.send_verification_email(user, token, request)
        
        # Log resend
        ip_address = get_client_ip(request)
        user_agent = get_user_agent(request)
        AuditLog.objects.create(
            user=user,
            action=AuditLog.ActionType.EMAIL_VERIFICATION,
            ip_address=ip_address,
            user_agent=user_agent,
            status='success',
            details={'email': user.email, 'resent': True}
        )
    
    @staticmethod
    def send_verification_email(user, token, request):
        """
        Send email verification email.
        
        Args:
            user: User instance
            token: Verification token
            request: HTTP request object
        """
        protocol = 'https' if request.is_secure() else 'http'
        domain = request.get_host()
        verification_url = f"{protocol}://{domain}/api/auth/verify-email/{token}/"
        
        subject = 'Verify Your Email Address'
        html_message = render_to_string('authentication/email/verify_email.html', {
            'user': user,
            'verification_url': verification_url,
            'site_name': settings.SITE_NAME if hasattr(settings, 'SITE_NAME') else 'Hospital Management System'
        })
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=False
        )
    
    @staticmethod
    def send_password_reset_email(user, token, request):
        """
        Send password reset email.
        
        Args:
            user: User instance
            token: Reset token
            request: HTTP request object
        """
        protocol = 'https' if request.is_secure() else 'http'
        domain = request.get_host()
        reset_url = f"{protocol}://{domain}/api/auth/reset-password/confirm/{token}/"
        
        subject = 'Reset Your Password'
        html_message = render_to_string('authentication/email/password_reset.html', {
            'user': user,
            'reset_url': reset_url,
            'site_name': settings.SITE_NAME if hasattr(settings, 'SITE_NAME') else 'Hospital Management System'
        })
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject,
            plain_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=html_message,
            fail_silently=False
        )
