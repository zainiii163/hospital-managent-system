"""
Authentication API views and viewsets.
"""
from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.utils import timezone
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserLoginSerializer,
    PasswordChangeSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    EmailVerificationSerializer,
    UserSessionSerializer,
    UserDeviceSerializer,
    AuditLogSerializer,
    TokenRefreshSerializer,
    LogoutSerializer
)
from .models import UserProfile, UserSession, UserDevice, AuditLog
from .services import AuthenticationService
from .redirects import get_dashboard_url_for_user
from .token_utils import TokenManager
from .permissions import (
    IsAdmin,
    CanManageUsers,
    CanViewAuditLogs,
    IsOwnerOrAdmin,
    IsSameUserOrAdmin
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """User registration view."""
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = UserRegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user, tokens = AuthenticationService.register_user(serializer.validated_data, request)
        
        return Response({
            'message': 'User registered successfully. Please check your email to verify your account.',
            'user': UserSerializer(user).data,
            'tokens': tokens
        }, status=status.HTTP_201_CREATED)


class LoginView(generics.GenericAPIView):
    """User login view."""
    permission_classes = [AllowAny]
    serializer_class = UserLoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            user, tokens, session = AuthenticationService.login_user(
                serializer.validated_data['email'],
                serializer.validated_data['password'],
                request
            )
            
            return Response({
                'message': 'Login successful',
                'user': UserSerializer(user).data,
                'tokens': tokens,
                'session': UserSessionSerializer(session).data,
                'redirect_url': get_dashboard_url_for_user(user),
            }, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(generics.GenericAPIView):
    """Logout view - blacklist the refresh token."""
    permission_classes = [IsAuthenticated]
    serializer_class = LogoutSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            AuthenticationService.logout_user(
                request.user,
                serializer.validated_data['refresh_token'],
                request
            )
            return Response({'message': 'Successfully logged out'}, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class TokenRefreshView(generics.GenericAPIView):
    """Refresh access token using refresh token."""
    permission_classes = [AllowAny]
    serializer_class = TokenRefreshSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            tokens = TokenManager.refresh_token(serializer.validated_data['refresh_token'])
            return Response(tokens, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class PasswordChangeView(generics.GenericAPIView):
    """Change password view."""
    permission_classes = [IsAuthenticated]
    serializer_class = PasswordChangeSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            AuthenticationService.change_password(
                request.user,
                serializer.validated_data['old_password'],
                serializer.validated_data['new_password'],
                request
            )
            return Response({'message': 'Password changed successfully'}, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetRequestView(generics.GenericAPIView):
    """Request password reset view."""
    permission_classes = [AllowAny]
    serializer_class = PasswordResetRequestSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        AuthenticationService.request_password_reset(
            serializer.validated_data['email'],
            request
        )
        
        return Response({
            'message': 'If an account with this email exists, a password reset link has been sent.'
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(generics.GenericAPIView):
    """Confirm password reset view."""
    permission_classes = [AllowAny]
    serializer_class = PasswordResetConfirmSerializer

    def post(self, request, token, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            AuthenticationService.confirm_password_reset(
                token,
                serializer.validated_data['new_password']
            )
            return Response({'message': 'Password reset successfully'}, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class EmailVerificationView(generics.GenericAPIView):
    """Verify email view."""
    permission_classes = [AllowAny]
    serializer_class = EmailVerificationSerializer

    def post(self, request, token, *args, **kwargs):
        serializer = self.get_serializer(data={'token': token})
        serializer.is_valid(raise_exception=True)
        
        try:
            AuthenticationService.verify_email(token)
            return Response({'message': 'Email verified successfully'}, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ResendVerificationEmailView(generics.GenericAPIView):
    """Resend email verification view."""
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        try:
            AuthenticationService.resend_verification_email(request.user, request)
            return Response({'message': 'Verification email sent successfully'}, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """User profile view."""
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(
            user=self.request.user
        )
        return profile


class UserViewSet(viewsets.ModelViewSet):
    """User viewset for managing users."""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ['list', 'destroy']:
            permission_classes = [CanManageUsers]
        elif self.action in ['update', 'partial_update']:
            permission_classes = [IsSameUserOrAdmin]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user information."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def lock(self, request, pk=None):
        """Lock a user account."""
        user = self.get_object()
        duration_minutes = request.data.get('duration_minutes', 30)
        user.lock_account(duration_minutes)
        return Response({'message': f'User account locked for {duration_minutes} minutes'})

    @action(detail=True, methods=['post'], permission_classes=[IsAdmin])
    def unlock(self, request, pk=None):
        """Unlock a user account."""
        user = self.get_object()
        user.reset_failed_attempts()
        return Response({'message': 'User account unlocked successfully'})


class UserSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """User session viewset for managing sessions."""
    serializer_class = UserSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserSession.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def revoke(self, request, pk=None):
        """Revoke a specific session."""
        session = self.get_object()
        session.is_active = False
        session.save(update_fields=['is_active'])
        return Response({'message': 'Session revoked successfully'})

    @action(detail=False, methods=['post'])
    def revoke_all(self, request):
        """Revoke all sessions except current."""
        current_session_token = request.META.get('HTTP_AUTHORIZATION', '').replace('Bearer ', '')
        UserSession.objects.filter(
            user=request.user,
            is_active=True
        ).exclude(session_token=current_session_token).update(is_active=False)
        return Response({'message': 'All other sessions revoked successfully'})


class UserDeviceViewSet(viewsets.ModelViewSet):
    """User device viewset for managing devices."""
    serializer_class = UserDeviceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserDevice.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def trust(self, request, pk=None):
        """Mark a device as trusted."""
        device = self.get_object()
        device.is_trusted = True
        device.save(update_fields=['is_trusted'])
        return Response({'message': 'Device marked as trusted'})

    @action(detail=True, methods=['post'])
    def untrust(self, request, pk=None):
        """Unmark a device as trusted."""
        device = self.get_object()
        device.is_trusted = False
        device.save(update_fields=['is_trusted'])
        return Response({'message': 'Device unmarked as trusted'})


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Audit log viewset for viewing audit logs."""
    serializer_class = AuditLogSerializer
    permission_classes = [CanViewAuditLogs]

    def get_queryset(self):
        queryset = AuditLog.objects.all()
        user_id = self.request.query_params.get('user_id')
        action = self.request.query_params.get('action')
        
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if action:
            queryset = queryset.filter(action=action)
        
        return queryset
