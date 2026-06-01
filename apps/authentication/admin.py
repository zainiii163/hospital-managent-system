from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserProfile, UserSession, UserDevice, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User admin."""
    list_display = ['email', 'username', 'first_name', 'last_name', 'role', 'is_email_verified', 'is_active', 'is_locked']
    list_filter = ['role', 'is_email_verified', 'is_phone_verified', 'is_active', 'is_staff', 'is_locked']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at', 'last_login_ip', 'last_login_time', 'password_changed_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'phone_number', 'date_of_birth', 'profile_picture')}),
        ('Role & Status', {'fields': ('role', 'is_email_verified', 'is_phone_verified', 'is_active', 'is_staff', 'is_superuser')}),
        ('Security', {'fields': ('failed_login_attempts', 'is_locked', 'locked_until', 'last_login_ip', 'last_login_time', 'password_changed_at')}),
        ('Tokens', {'fields': ('email_verification_token', 'email_verification_token_expires', 'password_reset_token', 'password_reset_token_expires')}),
        ('Important dates', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2', 'role'),
        }),
    )
    
    actions = ['unlock_accounts', 'reset_failed_attempts']
    
    def unlock_accounts(self, request, queryset):
        """Unlock selected accounts."""
        count = 0
        for user in queryset:
            if user.is_locked:
                user.reset_failed_attempts()
                count += 1
        self.message_user(request, f'{count} account(s) unlocked successfully.')
    unlock_accounts.short_description = 'Unlock selected accounts'
    
    def reset_failed_attempts(self, request, queryset):
        """Reset failed login attempts for selected accounts."""
        count = queryset.update(failed_login_attempts=0, is_locked=False, locked_until=None)
        self.message_user(request, f'{count} account(s) had failed attempts reset.')
    reset_failed_attempts.short_description = 'Reset failed attempts'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """User Profile admin."""
    list_display = ['user', 'gender', 'city', 'country']
    list_filter = ['gender', 'country']
    search_fields = ['user__email', 'user__username', 'city', 'country']
    raw_id_fields = ['user']


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    """User Session admin."""
    list_display = ['user', 'ip_address', 'device_type', 'browser', 'is_active', 'created_at', 'expires_at']
    list_filter = ['is_active', 'device_type', 'browser', 'os']
    search_fields = ['user__email', 'ip_address', 'session_token']
    readonly_fields = ['created_at', 'last_activity']
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False


@admin.register(UserDevice)
class UserDeviceAdmin(admin.ModelAdmin):
    """User Device admin."""
    list_display = ['user', 'device_name', 'device_type', 'browser', 'os', 'is_trusted', 'last_used']
    list_filter = ['is_trusted', 'device_type', 'browser', 'os']
    search_fields = ['user__email', 'device_name', 'device_id']
    readonly_fields = ['first_seen', 'last_used']
    date_hierarchy = 'first_seen'


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Audit Log admin."""
    list_display = ['user', 'action', 'ip_address', 'status', 'timestamp']
    list_filter = ['action', 'status', 'timestamp']
    search_fields = ['user__email', 'ip_address', 'action']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
