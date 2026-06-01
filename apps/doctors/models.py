from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class Department(models.Model):
    """Hospital departments."""
    name = models.CharField(_('name'), max_length=200, unique=True)
    code = models.CharField(_('code'), max_length=20, unique=True)
    description = models.TextField(_('description'), blank=True)
    floor = models.IntegerField(_('floor'), null=True, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'departments'
        verbose_name = _('Department')
        verbose_name_plural = _('Departments')
        ordering = ['name']

    def __str__(self):
        return self.name


class Specialization(models.Model):
    """Doctor specializations."""
    name = models.CharField(_('name'), max_length=200, unique=True)
    code = models.CharField(_('code'), max_length=20, unique=True)
    description = models.TextField(_('description'), blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'specializations'
        verbose_name = _('Specialization')
        verbose_name_plural = _('Specializations')
        ordering = ['name']

    def __str__(self):
        return self.name


class Doctor(models.Model):
    """Doctor profile with specialization and schedule."""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('on_leave', 'On Leave'),
        ('inactive', 'Inactive'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='doctor'
    )
    doctor_id = models.CharField(
        _('doctor ID'),
        max_length=20,
        unique=True
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        related_name='doctors'
    )
    specializations = models.ManyToManyField(
        Specialization,
        related_name='doctors'
    )
    license_number = models.CharField(
        _('license number'),
        max_length=100,
        unique=True
    )
    qualification = models.TextField(_('qualification'))
    experience_years = models.IntegerField(
        _('experience years'),
        default=0
    )
    consultation_fee = models.DecimalField(
        _('consultation fee'),
        max_digits=10,
        decimal_places=2,
        default=0
    )
    available_from = models.TimeField(_('available from'), null=True, blank=True)
    available_to = models.TimeField(_('available to'), null=True, blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    bio = models.TextField(_('bio'), blank=True)
    rating = models.FloatField(_('rating'), default=0.0)
    total_reviews = models.IntegerField(_('total reviews'), default=0)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'doctors'
        verbose_name = _('Doctor')
        verbose_name_plural = _('Doctors')
        ordering = ['-rating', 'user__last_name']

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} ({self.doctor_id})"


class DoctorSchedule(models.Model):
    """Doctor weekly schedule."""
    DAY_CHOICES = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    day_of_week = models.CharField(
        _('day of week'),
        max_length=10,
        choices=DAY_CHOICES
    )
    start_time = models.TimeField(_('start time'))
    end_time = models.TimeField(_('end time'))
    is_available = models.BooleanField(_('available'), default=True)

    class Meta:
        db_table = 'doctor_schedules'
        verbose_name = _('Doctor Schedule')
        verbose_name_plural = _('Doctor Schedules')
        unique_together = ['doctor', 'day_of_week']
        ordering = ['doctor', 'day_of_week']

    def __str__(self):
        return f"{self.doctor} - {self.day_of_week}"


class DoctorAvailability(models.Model):
    """Specific date availability for doctors (exceptions to weekly schedule)."""
    AVAILABILITY_STATUS = [
        ('available', 'Available'),
        ('unavailable', 'Unavailable'),
        ('emergency_only', 'Emergency Only'),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='availabilities'
    )
    date = models.DateField(_('date'))
    start_time = models.TimeField(_('start time'), null=True, blank=True)
    end_time = models.TimeField(_('end time'), null=True, blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=AVAILABILITY_STATUS,
        default='available'
    )
    reason = models.TextField(_('reason'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'doctor_availabilities'
        verbose_name = _('Doctor Availability')
        verbose_name_plural = _('Doctor Availabilities')
        unique_together = ['doctor', 'date']
        ordering = ['date']

    def __str__(self):
        return f"{self.doctor} - {self.date}"


class PatientNote(models.Model):
    """Doctor's private notes about patients."""
    NOTE_TYPE = [
        ('general', 'General'),
        ('diagnosis', 'Diagnosis'),
        ('treatment', 'Treatment'),
        ('follow_up', 'Follow-up'),
        ('alert', 'Alert'),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='patient_notes'
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='doctor_notes'
    )
    note_type = models.CharField(
        _('note type'),
        max_length=20,
        choices=NOTE_TYPE,
        default='general'
    )
    title = models.CharField(_('title'), max_length=200)
    content = models.TextField(_('content'))
    is_private = models.BooleanField(_('private'), default=True)
    is_alert = models.BooleanField(_('alert'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'patient_notes'
        verbose_name = _('Patient Note')
        verbose_name_plural = _('Patient Notes')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['doctor', 'patient']),
            models.Index(fields=['note_type']),
            models.Index(fields=['is_alert']),
        ]

    def __str__(self):
        return f"{self.doctor} - {self.patient}: {self.title}"


class DoctorReport(models.Model):
    """Reports uploaded by doctors for patients."""
    REPORT_TYPE = [
        ('lab_result', 'Lab Result'),
        ('imaging', 'Imaging'),
        ('consultation', 'Consultation'),
        ('discharge', 'Discharge Summary'),
        ('referral', 'Referral'),
        ('other', 'Other'),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='reports'
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='doctor_reports'
    )
    report_type = models.CharField(
        _('report type'),
        max_length=20,
        choices=REPORT_TYPE,
        default='consultation'
    )
    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    file = models.FileField(
        _('file'),
        upload_to='doctor_reports/%Y/%m/'
    )
    file_size = models.PositiveIntegerField(_('file size (bytes)'), null=True, blank=True)
    report_date = models.DateField(_('report date'), default=timezone.now)
    is_confidential = models.BooleanField(_('confidential'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'doctor_reports'
        verbose_name = _('Doctor Report')
        verbose_name_plural = _('Doctor Reports')
        ordering = ['-report_date', '-created_at']
        indexes = [
            models.Index(fields=['doctor', 'patient']),
            models.Index(fields=['report_type']),
        ]

    def __str__(self):
        return f"{self.doctor} - {self.patient}: {self.title}"

    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)


class DoctorProfileStats(models.Model):
    """Statistics and metrics for doctor profiles."""
    doctor = models.OneToOneField(
        Doctor,
        on_delete=models.CASCADE,
        related_name='stats'
    )
    total_patients = models.PositiveIntegerField(default=0)
    total_appointments = models.PositiveIntegerField(default=0)
    completed_appointments = models.PositiveIntegerField(default=0)
    cancelled_appointments = models.PositiveIntegerField(default=0)
    average_rating = models.FloatField(default=0.0)
    total_reviews = models.PositiveIntegerField(default=0)
    total_prescriptions = models.PositiveIntegerField(default=0)
    total_reports = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'doctor_profile_stats'
        verbose_name = _('Doctor Profile Stats')
        verbose_name_plural = _('Doctor Profile Stats')

    def __str__(self):
        return f"Stats for {self.doctor}"
