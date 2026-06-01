"""
Frontend authentication views for handling login/register with role-based redirection.
"""
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.views.generic import TemplateView
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

from apps.patients.profile_utils import ensure_patient_profile
from .audit_utils import log_login_success, log_login_failure
from .redirects import get_dashboard_url_for_user
from .totp_service import generate_totp_secret, verify_totp, get_qr_code_base64, get_totp_uri

User = get_user_model()


class LoginView(TemplateView):
    """Frontend login view."""
    template_name = 'authentication/login.html'

    def post(self, request):
        email = (request.POST.get('email') or '').strip().lower()
        password = request.POST.get('password') or ''
        
        if email and password:
            user = authenticate(request, username=email, password=password)
            
            if user is not None:
                if user.is_account_locked():
                    messages.error(request, 'Your account has been temporarily locked due to too many failed login attempts. Please try again later.')
                    return render(request, self.template_name)

                if user.is_2fa_enabled:
                    request.session['pending_2fa_user_id'] = user.id
                    return redirect('verify_2fa')
                
                login(request, user)
                user.reset_failed_attempts()
                log_login_success(user, request)
                
                # Redirect based on role
                redirect_url = self.get_redirect_url(user)
                return redirect(redirect_url)
            else:
                # Try to find user to increment failed attempts
                try:
                    user_obj = User.objects.get(email=email)
                    user_obj.increment_failed_attempts()
                    messages.error(request, 'Invalid email or password.')
                except User.DoesNotExist:
                    log_login_failure(email, request)
                    messages.error(request, 'Invalid email or password.')
        
        return render(request, self.template_name)
    
    def get_redirect_url(self, user):
        """Get redirect URL based on user role."""
        return get_dashboard_url_for_user(user)


class RegisterView(TemplateView):
    """Frontend registration view."""
    template_name = 'authentication/register.html'

    def post(self, request):
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        role = User.UserRole.PATIENT  # Public registration is patient-only
        phone_number = request.POST.get('phone_number', '')
        
        # Validation
        if not all([email, password, confirm_password, first_name, last_name]):
            messages.error(request, 'All required fields must be filled.')
            return render(request, self.template_name)
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return render(request, self.template_name)
        
        if len(password) < 8:
            messages.error(request, 'Password must be at least 8 characters long.')
            return render(request, self.template_name)
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'A user with this email already exists.')
            return render(request, self.template_name)
        
        # Create user
        try:
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role=role,
                phone_number=phone_number
            )

            ensure_patient_profile(user, phone_number=phone_number)
            
            # Generate email verification token
            user.generate_email_verification_token()
            
            messages.success(request, 'Registration successful! Please check your email to verify your account.')
            return redirect('login')
            
        except Exception as e:
            messages.error(request, f'An error occurred during registration: {str(e)}')
            return render(request, self.template_name)


class LogoutView(TemplateView):
    """Frontend logout view."""
    
    def get(self, request):
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
        return redirect('website:home')


class PasswordResetView(TemplateView):
    """Frontend password reset view."""
    template_name = 'authentication/password_reset.html'

    def post(self, request):
        email = request.POST.get('email')
        
        if email:
            try:
                user = User.objects.get(email=email)
                user.generate_password_reset_token()
                # In production, send email here
                messages.success(request, 'If an account with this email exists, a password reset link has been sent.')
            except User.DoesNotExist:
                messages.success(request, 'If an account with this email exists, a password reset link has been sent.')
        
        return render(request, self.template_name)


class VerifyEmailView(TemplateView):
    """Email verification view."""
    template_name = 'authentication/email_verification.html'

    def get(self, request, token):
        try:
            user = User.objects.get(email_verification_token=token)
            
            if user.email_verification_token_expires and user.email_verification_token_expires < timezone.now():
                messages.error(request, 'The verification link has expired. Please request a new one.')
                return redirect('login')
            
            user.is_email_verified = True
            user.email_verification_token = ''
            user.email_verification_token_expires = None
            user.save()
            
            messages.success(request, 'Email verified successfully! You can now login.')
            return redirect('login')
            
        except User.DoesNotExist:
            messages.error(request, 'Invalid verification link.')
            return redirect('login')


class VerifyTwoFactorLoginView(TemplateView):
    """Second step of login when 2FA is enabled."""
    template_name = 'authentication/verify_2fa.html'

    def get(self, request):
        if not request.session.get('pending_2fa_user_id'):
            return redirect('login')
        return render(request, self.template_name)

    def post(self, request):
        user_id = request.session.get('pending_2fa_user_id')
        if not user_id:
            return redirect('login')

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return redirect('login')

        code = request.POST.get('code', '').strip()
        if verify_totp(user, code):
            login(request, user)
            user.reset_failed_attempts()
            log_login_success(user, request)
            del request.session['pending_2fa_user_id']
            return redirect(get_dashboard_url_for_user(user))

        messages.error(request, 'Invalid authentication code. Please try again.')
        return render(request, self.template_name)


class TwoFactorSetupView(TemplateView):
    """Enable TOTP 2FA for the logged-in user."""
    template_name = 'authentication/setup_2fa.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        if request.user.is_2fa_enabled:
            messages.info(request, 'Two-factor authentication is already enabled.')
            return redirect('dashboard:settings')

        secret = request.session.get('pending_totp_secret')
        if not secret:
            secret = generate_totp_secret()
            request.session['pending_totp_secret'] = secret

        qr_data = get_qr_code_base64(request.user, secret)
        return render(request, self.template_name, {
            'secret': secret,
            'qr_data': qr_data,
            'totp_uri': get_totp_uri(request.user, secret),
        })

    def post(self, request):
        secret = request.session.get('pending_totp_secret')
        code = request.POST.get('code', '').strip()

        if not secret or not verify_totp(request.user, code, secret=secret):
            messages.error(request, 'Invalid code. Scan the QR code and enter the current 6-digit code.')
            return redirect('setup_2fa')

        request.user.totp_secret = secret
        request.user.is_2fa_enabled = True
        request.user.save(update_fields=['totp_secret', 'is_2fa_enabled'])
        del request.session['pending_totp_secret']
        messages.success(request, 'Two-factor authentication enabled successfully.')
        return redirect('dashboard:settings')


class TwoFactorDisableView(TemplateView):
    """Disable TOTP 2FA."""

    def post(self, request):
        if not request.user.is_authenticated:
            return redirect('login')

        code = request.POST.get('code', '').strip()
        if not verify_totp(request.user, code):
            messages.error(request, 'Invalid code. 2FA was not disabled.')
            return redirect('dashboard:settings')

        request.user.totp_secret = ''
        request.user.is_2fa_enabled = False
        request.user.save(update_fields=['totp_secret', 'is_2fa_enabled'])
        messages.success(request, 'Two-factor authentication has been disabled.')
        return redirect('dashboard:settings')
