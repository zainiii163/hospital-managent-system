from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class LabTest(models.Model):
    """Laboratory test catalog."""
    CATEGORY_CHOICES = [
        ('blood', 'Blood Test'),
        ('urine', 'Urine Test'),
        ('imaging', 'Imaging'),
        ('pathology', 'Pathology'),
        ('microbiology', 'Microbiology'),
        ('biochemistry', 'Biochemistry'),
        ('other', 'Other'),
    ]

    name = models.CharField(_('name'), max_length=200)
    code = models.CharField(_('code'), max_length=50, unique=True)
    category = models.CharField(
        _('category'),
        max_length=20,
        choices=CATEGORY_CHOICES
    )
    description = models.TextField(_('description'), blank=True)
    sample_type = models.CharField(_('sample type'), max_length=100)
    normal_range = models.TextField(_('normal range'), blank=True)
    price = models.DecimalField(
        _('price'),
        max_digits=10,
        decimal_places=2
    )
    preparation_instructions = models.TextField(
        _('preparation instructions'),
        blank=True
    )
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lab_tests'
        verbose_name = _('Lab Test')
        verbose_name_plural = _('Lab Tests')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class LabRequest(models.Model):
    """Laboratory test request."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sample_collected', 'Sample Collected'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PRIORITY_CHOICES = [
        ('routine', 'Routine'),
        ('urgent', 'Urgent'),
        ('emergency', 'Emergency'),
    ]

    request_id = models.CharField(
        _('request ID'),
        max_length=30,
        unique=True
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='lab_requests'
    )
    doctor = models.ForeignKey(
        'doctors.Doctor',
        on_delete=models.SET_NULL,
        null=True,
        related_name='lab_requests'
    )
    appointment = models.ForeignKey(
        'appointments.Appointment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lab_requests'
    )
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='routine'
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    clinical_notes = models.TextField(_('clinical notes'), blank=True)
    requested_at = models.DateTimeField(auto_now_add=True)
    sample_collected_at = models.DateTimeField(
        _('sample collected at'),
        null=True,
        blank=True
    )
    completed_at = models.DateTimeField(
        _('completed at'),
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lab_requests'
        verbose_name = _('Lab Request')
        verbose_name_plural = _('Lab Requests')
        ordering = ['-requested_at']

    def __str__(self):
        return f"{self.request_id} - {self.patient}"


class LabRequestItem(models.Model):
    """Individual test items in a lab request."""
    lab_request = models.ForeignKey(
        LabRequest,
        on_delete=models.CASCADE,
        related_name='items'
    )
    lab_test = models.ForeignKey(
        LabTest,
        on_delete=models.CASCADE,
        related_name='request_items'
    )
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        db_table = 'lab_request_items'
        verbose_name = _('Lab Request Item')
        verbose_name_plural = _('Lab Request Items')

    def __str__(self):
        return f"{self.lab_test.name}"


class LabResult(models.Model):
    """Laboratory test results."""
    lab_request_item = models.OneToOneField(
        LabRequestItem,
        on_delete=models.CASCADE,
        related_name='result'
    )
    result_value = models.TextField(_('result value'))
    is_abnormal = models.BooleanField(_('abnormal'), default=False)
    notes = models.TextField(_('notes'), blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='performed_lab_results'
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_lab_results'
    )
    verified_at = models.DateTimeField(
        _('verified at'),
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lab_results'
        verbose_name = _('Lab Result')
        verbose_name_plural = _('Lab Results')
        ordering = ['-created_at']

    def __str__(self):
        return f"Result for {self.lab_request_item.lab_test.name}"
