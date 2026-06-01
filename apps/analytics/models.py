from django.db import models
from django.utils.translation import gettext_lazy as _


class Report(models.Model):
    """Analytics report model."""
    REPORT_TYPE_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('custom', 'Custom'),
    ]

    CATEGORY_CHOICES = [
        ('appointments', 'Appointments'),
        ('patients', 'Patients'),
        ('revenue', 'Revenue'),
        ('inventory', 'Inventory'),
        ('staff', 'Staff'),
        ('laboratory', 'Laboratory'),
        ('pharmacy', 'Pharmacy'),
    ]

    name = models.CharField(_('name'), max_length=200)
    report_type = models.CharField(
        _('report type'),
        max_length=20,
        choices=REPORT_TYPE_CHOICES
    )
    category = models.CharField(
        _('category'),
        max_length=20,
        choices=CATEGORY_CHOICES
    )
    description = models.TextField(_('description'), blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(
        'authentication.User',
        on_delete=models.SET_NULL,
        null=True
    )
    data = models.JSONField(_('data'), default=dict)
    file_path = models.CharField(_('file path'), max_length=500, blank=True)

    class Meta:
        db_table = 'reports'
        verbose_name = _('Report')
        verbose_name_plural = _('Reports')
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.name} - {self.generated_at}"


class DashboardWidget(models.Model):
    """Dashboard widget configuration."""
    WIDGET_TYPE_CHOICES = [
        ('chart', 'Chart'),
        ('counter', 'Counter'),
        ('table', 'Table'),
        ('list', 'List'),
    ]

    name = models.CharField(_('name'), max_length=200)
    widget_type = models.CharField(
        _('widget type'),
        max_length=20,
        choices=WIDGET_TYPE_CHOICES
    )
    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    config = models.JSONField(_('config'), default=dict)
    position = models.IntegerField(_('position'), default=0)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dashboard_widgets'
        verbose_name = _('Dashboard Widget')
        verbose_name_plural = _('Dashboard Widgets')
        ordering = ['position']

    def __str__(self):
        return self.name


class Metric(models.Model):
    """Custom metric for tracking."""
    name = models.CharField(_('name'), max_length=200)
    code = models.CharField(_('code'), max_length=50, unique=True)
    description = models.TextField(_('description'), blank=True)
    value = models.DecimalField(_('value'), max_digits=20, decimal_places=2)
    unit = models.CharField(_('unit'), max_length=50, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)
    category = models.CharField(_('category'), max_length=100, blank=True)

    class Meta:
        db_table = 'metrics'
        verbose_name = _('Metric')
        verbose_name_plural = _('Metrics')
        ordering = ['-recorded_at']

    def __str__(self):
        return f"{self.name}: {self.value} {self.unit}"
