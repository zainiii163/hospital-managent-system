from django.db import models
from django.utils.translation import gettext_lazy as _


class DashboardLayout(models.Model):
    """Dashboard layout configuration for users."""
    user = models.OneToOneField(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='dashboard_layout'
    )
    widgets = models.JSONField(_('widgets'), default=list)
    theme = models.CharField(
        _('theme'),
        max_length=20,
        choices=[('light', 'Light'), ('dark', 'Dark')],
        default='light'
    )
    sidebar_collapsed = models.BooleanField(_('sidebar collapsed'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dashboard_layouts'
        verbose_name = _('Dashboard Layout')
        verbose_name_plural = _('Dashboard Layouts')

    def __str__(self):
        return f"{self.user.username}'s Dashboard"


class Notification(models.Model):
    """Dashboard notifications."""
    NOTIFICATION_TYPES = [
        ('info', 'Info'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]

    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='dashboard_notifications'
    )
    title = models.CharField(_('title'), max_length=200)
    message = models.TextField(_('message'))
    notification_type = models.CharField(
        _('type'),
        max_length=20,
        choices=NOTIFICATION_TYPES,
        default='info'
    )
    is_read = models.BooleanField(_('read'), default=False)
    action_url = models.CharField(_('action URL'), max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'dashboard_notifications'
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class ActivityLog(models.Model):
    """User activity logs for dashboard."""
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='activity_logs',
        null=True,
        blank=True
    )
    action = models.CharField(_('action'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'activity_logs'
        verbose_name = _('Activity Log')
        verbose_name_plural = _('Activity Logs')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user or 'System'} - {self.action}"


class SystemHealth(models.Model):
    """System health metrics."""
    metric_name = models.CharField(_('metric name'), max_length=200)
    metric_value = models.JSONField(_('metric value'))
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=[('healthy', 'Healthy'), ('warning', 'Warning'), ('critical', 'Critical')],
        default='healthy'
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'system_health'
        verbose_name = _('System Health')
        verbose_name_plural = _('System Health')
        ordering = ['-recorded_at']

    def __str__(self):
        return f"{self.metric_name} - {self.status}"
