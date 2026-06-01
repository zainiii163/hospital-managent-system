from rest_framework import serializers
from .models import Notification, NotificationTemplate, NotificationLog, NotificationPreference


class NotificationSerializer(serializers.ModelSerializer):
    recipient_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Notification
        fields = [
            'id', 'recipient', 'recipient_name', 'notification_type',
            'title', 'message', 'data', 'status', 'priority',
            'action_url', 'sent_at', 'read_at'
        ]
        read_only_fields = ['id', 'sent_at', 'read_at']
    
    def get_recipient_name(self, obj):
        return obj.recipient.get_full_name() or obj.recipient.email


class NotificationTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationTemplate
        fields = [
            'id', 'name', 'code', 'subject', 'body', 'channel',
            'variables', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NotificationLogSerializer(serializers.ModelSerializer):
    recipient_name = serializers.SerializerMethodField()
    template_name = serializers.SerializerMethodField()
    
    class Meta:
        model = NotificationLog
        fields = [
            'id', 'recipient', 'recipient_name', 'template',
            'template_name', 'channel', 'recipient_address',
            'subject', 'content', 'status', 'error_message',
            'sent_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'sent_at']
    
    def get_recipient_name(self, obj):
        return obj.recipient.get_full_name() if obj.recipient else None
    
    def get_template_name(self, obj):
        return obj.template.name if obj.template else None


class NotificationPreferenceSerializer(serializers.ModelSerializer):
    user_email = serializers.SerializerMethodField()
    
    class Meta:
        model = NotificationPreference
        fields = [
            'id', 'user', 'user_email', 'email_notifications',
            'sms_notifications', 'push_notifications',
            'in_app_notifications', 'appointment_reminders',
            'prescription_alerts', 'lab_result_alerts',
            'payment_alerts', 'marketing_emails'
        ]
        read_only_fields = ['id', 'user']
    
    def get_user_email(self, obj):
        return obj.user.email
