from rest_framework import serializers
from .models import DashboardLayout, Notification, ActivityLog, SystemHealth


class DashboardLayoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardLayout
        fields = ['id', 'user', 'widgets', 'theme', 'sidebar_collapsed', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'user', 'title', 'message', 'notification_type', 'is_read', 'action_url', 'created_at']
        read_only_fields = ['created_at']


class ActivityLogSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = ActivityLog
        fields = ['id', 'user', 'username', 'action', 'description', 'ip_address', 'user_agent', 'created_at']
        read_only_fields = ['created_at']


class SystemHealthSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemHealth
        fields = ['id', 'metric_name', 'metric_value', 'status', 'recorded_at']
        read_only_fields = ['recorded_at']
