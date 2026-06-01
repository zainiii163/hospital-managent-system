from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Notification(models.Model):
    """Notification model for in-app notifications."""
    TYPE_CHOICES = [
        ('appointment', 'Appointment'),
        ('prescription', 'Prescription'),
        ('lab_result', 'Lab Result'),
        ('payment', 'Payment'),
        ('system', 'System'),
        ('alert', 'Alert'),
    ]
    
    STATUS_CHOICES = [
        ('unread', 'Unread'),
        ('read', 'Read'),
        ('archived', 'Archived'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    notification_type = models.CharField(
        _('notification type'),
        max_length=20,
        choices=TYPE_CHOICES
    )
    title = models.CharField(_('title'), max_length=200)
    message = models.TextField(_('message'))
    data = models.JSONField(_('data'), null=True, blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='unread'
    )
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
        default='medium'
    )
    action_url = models.CharField(_('action URL'), max_length=500, blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(_('read at'), null=True, blank=True)

    class Meta:
        db_table = 'notifications'
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['recipient', 'status']),
            models.Index(fields=['sent_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.recipient}"


class NotificationTemplate(models.Model):
    """Notification templates for different types."""
    CHANNEL_CHOICES = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('push', 'Push Notification'),
        ('in_app', 'In-App'),
    ]

    name = models.CharField(_('name'), max_length=200, unique=True)
    code = models.CharField(_('code'), max_length=50, unique=True)
    subject = models.CharField(_('subject'), max_length=200, blank=True)
    body = models.TextField(_('body'))
    channel = models.CharField(
        _('channel'),
        max_length=20,
        choices=CHANNEL_CHOICES
    )
    variables = models.JSONField(_('variables'), default=list)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'notification_templates'
        verbose_name = _('Notification Template')
        verbose_name_plural = _('Notification Templates')
        ordering = ['name']

    def __str__(self):
        return self.name


class NotificationLog(models.Model):
    """Log of sent notifications."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('delivered', 'Delivered'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True
    )
    channel = models.CharField(_('channel'), max_length=20)
    recipient_address = models.CharField(
        _('recipient address'),
        max_length=200
    )
    subject = models.CharField(_('subject'), max_length=200, blank=True)
    content = models.TextField(_('content'))
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    error_message = models.TextField(_('error message'), blank=True)
    sent_at = models.DateTimeField(_('sent at'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notification_logs'
        verbose_name = _('Notification Log')
        verbose_name_plural = _('Notification Logs')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.channel} - {self.recipient_address}"


class NotificationPreference(models.Model):
    """User notification preferences."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notification_preferences'
    )
    email_notifications = models.BooleanField(
        _('email notifications'),
        default=True
    )
    sms_notifications = models.BooleanField(
        _('SMS notifications'),
        default=False
    )
    push_notifications = models.BooleanField(
        _('push notifications'),
        default=True
    )
    in_app_notifications = models.BooleanField(
        _('in-app notifications'),
        default=True
    )
    appointment_reminders = models.BooleanField(
        _('appointment reminders'),
        default=True
    )
    prescription_alerts = models.BooleanField(
        _('prescription alerts'),
        default=True
    )
    lab_result_alerts = models.BooleanField(
        _('lab result alerts'),
        default=True
    )
    payment_alerts = models.BooleanField(
        _('payment alerts'),
        default=True
    )
    marketing_emails = models.BooleanField(
        _('marketing emails'),
        default=False
    )

    class Meta:
        db_table = 'notification_preferences'
        verbose_name = _('Notification Preference')
        verbose_name_plural = _('Notification Preferences')

    def __str__(self):
        return f"{self.user.email}'s preferences"
