from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
import secrets


class User(AbstractUser):
    """
    Custom user model extending AbstractUser with enterprise features.
    """
    class UserRole(models.TextChoices):
        ADMIN = 'admin', _('Admin')
        DOCTOR = 'doctor', _('Doctor')
        RECEPTIONIST = 'receptionist', _('Receptionist')
        PHARMACIST = 'pharmacist', _('Pharmacist')
        LAB_STAFF = 'lab_staff', _('Lab Staff')
        PATIENT = 'patient', _('Patient')

    email = models.EmailField(_('email address'), unique=True)
    phone_number = models.CharField(_('phone number'), max_length=20, blank=True)
    role = models.CharField(
        _('role'),
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.PATIENT
    )
    date_of_birth = models.DateField(_('date of birth'), null=True, blank=True)
    profile_picture = models.ImageField(
        _('profile picture'),
        upload_to='profile_pictures/',
        null=True,
        blank=True
    )
    is_email_verified = models.BooleanField(_('email verified'), default=False)
    is_phone_verified = models.BooleanField(_('phone verified'), default=False)
    
    # Security features
    failed_login_attempts = models.PositiveIntegerField(default=0)
    is_locked = models.BooleanField(default=False)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_login_time = models.DateTimeField(null=True, blank=True)
    password_changed_at = models.DateTimeField(auto_now_add=True)
    
    # Email verification
    email_verification_token = models.CharField(max_length=255, blank=True)
    email_verification_token_expires = models.DateTimeField(null=True, blank=True)
    
    # Password reset
    password_reset_token = models.CharField(max_length=255, blank=True)
    password_reset_token_expires = models.DateTimeField(null=True, blank=True)

    # Two-factor authentication (TOTP)
    totp_secret = models.CharField(_('TOTP secret'), max_length=64, blank=True)
    is_2fa_enabled = models.BooleanField(_('2FA enabled'), default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['role']),
            models.Index(fields=['is_email_verified']),
            models.Index(fields=['is_locked']),
        ]
        permissions = [
            ('access_patients', 'Can access patient management'),
            ('access_doctors', 'Can access doctor management'),
            ('access_appointments', 'Can manage appointments'),
            ('access_pharmacy', 'Can access pharmacy module'),
            ('access_laboratory', 'Can access laboratory module'),
            ('access_billing', 'Can access billing module'),
            ('access_analytics', 'Can access analytics dashboard'),
            ('access_ai_admin', 'Can access AI admin tools'),
            ('manage_staff', 'Can manage staff users'),
            ('view_audit_logs', 'Can view audit logs'),
        ]

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def is_account_locked(self):
        """Check if account is currently locked."""
        if not self.is_locked:
            return False
        if self.locked_until and self.locked_until < timezone.now():
            self.is_locked = False
            self.failed_login_attempts = 0
            self.locked_until = None
            self.save(update_fields=['is_locked', 'failed_login_attempts', 'locked_until'])
            return False
        return True
    
    def lock_account(self, duration_minutes=30):
        """Lock account for specified duration."""
        self.is_locked = True
        self.locked_until = timezone.now() + timezone.timedelta(minutes=duration_minutes)
        self.save(update_fields=['is_locked', 'locked_until'])
    
    def increment_failed_attempts(self, max_attempts=5):
        """Increment failed login attempts and lock if threshold reached."""
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= max_attempts:
            self.lock_account()
        else:
            self.save(update_fields=['failed_login_attempts'])
    
    def reset_failed_attempts(self):
        """Reset failed login attempts."""
        self.failed_login_attempts = 0
        self.is_locked = False
        self.locked_until = None
        self.save(update_fields=['failed_login_attempts', 'is_locked', 'locked_until'])
    
    def generate_email_verification_token(self):
        """Generate email verification token."""
        self.email_verification_token = secrets.token_urlsafe(32)
        self.email_verification_token_expires = timezone.now() + timezone.timedelta(hours=24)
        self.save(update_fields=['email_verification_token', 'email_verification_token_expires'])
        return self.email_verification_token
    
    def generate_password_reset_token(self):
        """Generate password reset token."""
        self.password_reset_token = secrets.token_urlsafe(32)
        self.password_reset_token_expires = timezone.now() + timezone.timedelta(hours=1)
        self.save(update_fields=['password_reset_token', 'password_reset_token_expires'])
        return self.password_reset_token


class UserProfile(models.Model):
    """
    Extended user profile for additional information.
    """
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )
    gender = models.CharField(
        _('gender'),
        max_length=10,
        choices=GENDER_CHOICES,
        blank=True
    )
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=100, blank=True)
    state = models.CharField(_('state'), max_length=100, blank=True)
    postal_code = models.CharField(_('postal code'), max_length=20, blank=True)
    country = models.CharField(_('country'), max_length=100, blank=True)
    emergency_contact_name = models.CharField(
        _('emergency contact name'),
        max_length=200,
        blank=True
    )
    emergency_contact_phone = models.CharField(
        _('emergency contact phone'),
        max_length=20,
        blank=True
    )
    blood_group = models.CharField(
        _('blood group'),
        max_length=5,
        blank=True
    )
    allergies = models.TextField(_('allergies'), blank=True)
    medical_conditions = models.TextField(_('medical conditions'), blank=True)

    class Meta:
        db_table = 'user_profiles'
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')

    def __str__(self):
        return f"{self.user.full_name}'s Profile"


class UserSession(models.Model):
    """
    Track user sessions for security and analytics.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    session_token = models.CharField(max_length=255, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    device_type = models.CharField(max_length=50, blank=True)
    browser = models.CharField(max_length=100, blank=True)
    os = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=200, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = 'user_sessions'
        verbose_name = _('User Session')
        verbose_name_plural = _('User Sessions')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['session_token']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.ip_address}"

    def is_expired(self):
        """Check if session is expired."""
        return timezone.now() > self.expires_at


class UserDevice(models.Model):
    """
    Track user devices for multi-device management.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='devices'
    )
    device_id = models.CharField(max_length=255, unique=True)
    device_name = models.CharField(max_length=200, blank=True)
    device_type = models.CharField(max_length=50)
    browser = models.CharField(max_length=100, blank=True)
    os = models.CharField(max_length=100, blank=True)
    is_trusted = models.BooleanField(default=False)
    last_used = models.DateTimeField(auto_now=True)
    first_seen = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_devices'
        verbose_name = _('User Device')
        verbose_name_plural = _('User Devices')
        ordering = ['-last_used']
        indexes = [
            models.Index(fields=['user', 'device_id']),
            models.Index(fields=['is_trusted']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.device_name or self.device_type}"


class AuditLog(models.Model):
    """
    Track user actions for security and compliance.
    """
    class ActionType(models.TextChoices):
        LOGIN = 'login', _('Login')
        LOGOUT = 'logout', _('Logout')
        PASSWORD_CHANGE = 'password_change', _('Password Change')
        PASSWORD_RESET = 'password_reset', _('Password Reset')
        EMAIL_VERIFICATION = 'email_verification', _('Email Verification')
        PROFILE_UPDATE = 'profile_update', _('Profile Update')
        ROLE_CHANGE = 'role_change', _('Role Change')
        ACCOUNT_LOCK = 'account_lock', _('Account Lock')
        ACCOUNT_UNLOCK = 'account_unlock', _('Account Unlock')
        FAILED_LOGIN = 'failed_login', _('Failed Login')
        TOKEN_REFRESH = 'token_refresh', _('Token Refresh')
        DEVICE_ADDED = 'device_added', _('Device Added')
        DEVICE_REMOVED = 'device_removed', _('Device Removed')

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=50, choices=ActionType.choices)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    details = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, default='success')
    error_message = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        verbose_name = _('Audit Log')
        verbose_name_plural = _('Audit Logs')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'action']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.user.email if self.user else 'Anonymous'} - {self.action}"
