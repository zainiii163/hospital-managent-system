from django.contrib import admin
from .models import DashboardLayout, Notification, ActivityLog, SystemHealth


@admin.register(DashboardLayout)
class DashboardLayoutAdmin(admin.ModelAdmin):
    list_display = ['user', 'theme', 'sidebar_collapsed', 'created_at', 'updated_at']
    list_filter = ['theme', 'sidebar_collapsed']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'notification_type', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['title', 'message', 'user__username']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'user', 'ip_address', 'created_at']
    list_filter = ['created_at']
    search_fields = ['action', 'description', 'user__username']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(SystemHealth)
class SystemHealthAdmin(admin.ModelAdmin):
    list_display = ['metric_name', 'status', 'recorded_at']
    list_filter = ['status', 'recorded_at']
    search_fields = ['metric_name']
    readonly_fields = ['recorded_at']
    date_hierarchy = 'recorded_at'
