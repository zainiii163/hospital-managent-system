from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator
from django.utils import timezone


class Patient(models.Model):
    """Patient model with comprehensive medical information."""
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]

    BLOOD_GROUP_CHOICES = [
        ('A+', 'A+'),
        ('A-', 'A-'),
        ('B+', 'B+'),
        ('B-', 'B-'),
        ('AB+', 'AB+'),
        ('AB-', 'AB-'),
        ('O+', 'O+'),
        ('O-', 'O-'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='patient'
    )
    patient_id = models.CharField(
        _('patient ID'),
        max_length=20,
        unique=True
    )
    date_of_birth = models.DateField(_('date of birth'))
    gender = models.CharField(
        _('gender'),
        max_length=10,
        choices=GENDER_CHOICES
    )
    blood_group = models.CharField(
        _('blood group'),
        max_length=5,
        choices=BLOOD_GROUP_CHOICES,
        blank=True
    )
    address = models.TextField(_('address'))
    phone_number = models.CharField(_('phone number'), max_length=20)
    emergency_contact_name = models.CharField(
        _('emergency contact name'),
        max_length=200
    )
    emergency_contact_phone = models.CharField(
        _('emergency contact phone'),
        max_length=20
    )
    insurance_provider = models.CharField(
        _('insurance provider'),
        max_length=200,
        blank=True
    )
    insurance_number = models.CharField(
        _('insurance number'),
        max_length=100,
        blank=True
    )
    allergies_text = models.TextField(_('allergies'), blank=True)
    chronic_conditions = models.TextField(_('chronic conditions'), blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'patients'
        verbose_name = _('Patient')
        verbose_name_plural = _('Patients')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient_id']),
            models.Index(fields=['user']),
            models.Index(fields=['blood_group']),
            models.Index(fields=['is_active']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.patient_id})"
    
    @property
    def age(self):
        """Calculate patient age."""
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )


class MedicalRecord(models.Model):
    """Medical record for a patient."""
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='medical_records'
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='medical_records'
    )
    visit_date = models.DateTimeField(_('visit date'))
    chief_complaint = models.TextField(_('chief complaint'))
    diagnosis = models.TextField(_('diagnosis'))
    symptoms = models.TextField(_('symptoms'))
    treatment = models.TextField(_('treatment'))
    prescription = models.TextField(_('prescription'), blank=True)
    notes = models.TextField(_('notes'), blank=True)
    follow_up_date = models.DateField(
        _('follow up date'),
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medical_records'
        verbose_name = _('Medical Record')
        verbose_name_plural = _('Medical Records')
        ordering = ['-visit_date']

    def __str__(self):
        return f"{self.patient} - {self.visit_date}"


class VitalSigns(models.Model):
    """Vital signs for a patient."""
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='vital_signs'
    )
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    recorded_at = models.DateTimeField(auto_now_add=True)
    temperature = models.FloatField(
        _('temperature (°C)'),
        null=True,
        blank=True
    )
    blood_pressure_systolic = models.IntegerField(
        _('blood pressure systolic'),
        null=True,
        blank=True
    )
    blood_pressure_diastolic = models.IntegerField(
        _('blood pressure diastolic'),
        null=True,
        blank=True
    )
    heart_rate = models.IntegerField(
        _('heart rate (bpm)'),
        null=True,
        blank=True
    )
    respiratory_rate = models.IntegerField(
        _('respiratory rate (bpm)'),
        null=True,
        blank=True
    )
    oxygen_saturation = models.FloatField(
        _('oxygen saturation (%)'),
        null=True,
        blank=True
    )
    weight = models.FloatField(_('weight (kg)'), null=True, blank=True)
    height = models.FloatField(_('height (cm)'), null=True, blank=True)
    notes = models.TextField(_('notes'), blank=True)

    class Meta:
        db_table = 'vital_signs'
        verbose_name = _('Vital Signs')
        verbose_name_plural = _('Vital Signs')
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['patient', 'recorded_at']),
            models.Index(fields=['recorded_at']),
        ]

    def __str__(self):
        return f"{self.patient} - {self.recorded_at}"


class Allergy(models.Model):
    """Patient allergy information."""
    SEVERITY_CHOICES = [
        ('mild', 'Mild'),
        ('moderate', 'Moderate'),
        ('severe', 'Severe'),
        ('life_threatening', 'Life Threatening'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='allergy_records'
    )
    allergen = models.CharField(_('allergen'), max_length=200)
    severity = models.CharField(
        _('severity'),
        max_length=20,
        choices=SEVERITY_CHOICES,
        default='moderate'
    )
    reaction = models.TextField(_('reaction'), blank=True)
    diagnosed_date = models.DateField(_('diagnosed date'), null=True, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'allergies'
        verbose_name = _('Allergy')
        verbose_name_plural = _('Allergies')
        ordering = ['-severity', 'allergen']
        indexes = [
            models.Index(fields=['patient', 'is_active']),
            models.Index(fields=['severity']),
        ]

    def __str__(self):
        return f"{self.patient} - {self.allergen}"


class EmergencyContact(models.Model):
    """Emergency contact information for patients."""
    RELATIONSHIP_CHOICES = [
        ('spouse', 'Spouse'),
        ('parent', 'Parent'),
        ('child', 'Child'),
        ('sibling', 'Sibling'),
        ('friend', 'Friend'),
        ('other', 'Other'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='emergency_contacts'
    )
    name = models.CharField(_('name'), max_length=200)
    relationship = models.CharField(
        _('relationship'),
        max_length=20,
        choices=RELATIONSHIP_CHOICES
    )
    phone_number = models.CharField(_('phone number'), max_length=20)
    secondary_phone = models.CharField(
        _('secondary phone'),
        max_length=20,
        blank=True
    )
    email = models.EmailField(_('email'), blank=True)
    address = models.TextField(_('address'), blank=True)
    is_primary = models.BooleanField(_('primary contact'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'emergency_contacts'
        verbose_name = _('Emergency Contact')
        verbose_name_plural = _('Emergency Contacts')
        ordering = ['-is_primary', 'name']
        indexes = [
            models.Index(fields=['patient', 'is_primary']),
        ]

    def __str__(self):
        return f"{self.patient} - {self.name} ({self.relationship})"


class MedicalReport(models.Model):
    """Medical reports and documents for patients."""
    REPORT_TYPE_CHOICES = [
        ('lab_result', 'Lab Result'),
        ('radiology', 'Radiology'),
        ('pathology', 'Pathology'),
        ('cardiology', 'Cardiology'),
        ('discharge_summary', 'Discharge Summary'),
        ('consultation', 'Consultation'),
        ('other', 'Other'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='medical_reports'
    )
    report_type = models.CharField(
        _('report type'),
        max_length=20,
        choices=REPORT_TYPE_CHOICES
    )
    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    file = models.FileField(
        _('file'),
        upload_to='medical_reports/%Y/%m/',
        validators=[FileExtensionValidator(
            allowed_extensions=['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx']
        )]
    )
    file_size = models.PositiveIntegerField(_('file size (bytes)'), null=True, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_reports'
    )
    report_date = models.DateField(_('report date'), null=True, blank=True)
    is_confidential = models.BooleanField(_('confidential'), default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medical_reports'
        verbose_name = _('Medical Report')
        verbose_name_plural = _('Medical Reports')
        ordering = ['-report_date', '-created_at']
        indexes = [
            models.Index(fields=['patient', 'report_type']),
            models.Index(fields=['report_date']),
            models.Index(fields=['is_confidential']),
        ]

    def __str__(self):
        return f"{self.patient} - {self.title}"

    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
        super().save(*args, **kwargs)


class Prescription(models.Model):
    """Prescription details for patients."""
    FREQUENCY_CHOICES = [
        ('once_daily', 'Once Daily'),
        ('twice_daily', 'Twice Daily'),
        ('three_times_daily', 'Three Times Daily'),
        ('four_times_daily', 'Four Times Daily'),
        ('every_8_hours', 'Every 8 Hours'),
        ('every_12_hours', 'Every 12 Hours'),
        ('every_24_hours', 'Every 24 Hours'),
        ('as_needed', 'As Needed'),
        ('before_meal', 'Before Meal'),
        ('after_meal', 'After Meal'),
        ('other', 'Other'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='medical_prescriptions'
    )
    medical_record = models.ForeignKey(
        MedicalRecord,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prescriptions'
    )
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='prescriptions'
    )
    medication_name = models.CharField(_('medication name'), max_length=200)
    dosage = models.CharField(_('dosage'), max_length=100)
    frequency = models.CharField(
        _('frequency'),
        max_length=20,
        choices=FREQUENCY_CHOICES
    )
    route = models.CharField(_('route'), max_length=50, blank=True)  # oral, IV, etc.
    duration = models.CharField(_('duration'), max_length=100, blank=True)
    quantity = models.CharField(_('quantity'), max_length=50, blank=True)
    refills = models.PositiveIntegerField(_('refills'), default=0)
    instructions = models.TextField(_('instructions'), blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    start_date = models.DateField(_('start date'), default=timezone.now)
    end_date = models.DateField(_('end date'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medical_prescriptions'
        verbose_name = _('Prescription')
        verbose_name_plural = _('Prescriptions')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient', 'is_active']),
            models.Index(fields=['doctor']),
            models.Index(fields=['start_date']),
        ]

    def __str__(self):
        return f"{self.patient} - {self.medication_name}"


class PatientTimeline(models.Model):
    """Timeline events for patient activities."""
    EVENT_TYPE_CHOICES = [
        ('registration', 'Registration'),
        ('appointment', 'Appointment'),
        ('medical_record', 'Medical Record'),
        ('prescription', 'Prescription'),
        ('lab_test', 'Lab Test'),
        ('report_upload', 'Report Upload'),
        ('vital_signs', 'Vital Signs'),
        ('admission', 'Admission'),
        ('discharge', 'Discharge'),
        ('surgery', 'Surgery'),
        ('emergency', 'Emergency'),
        ('other', 'Other'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='timeline_events'
    )
    event_type = models.CharField(
        _('event type'),
        max_length=20,
        choices=EVENT_TYPE_CHOICES
    )
    title = models.CharField(_('title'), max_length=200)
    description = models.TextField(_('description'), blank=True)
    related_record_id = models.PositiveIntegerField(_('related record id'), null=True, blank=True)
    related_record_type = models.CharField(_('related record type'), max_length=50, blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='timeline_events'
    )
    timestamp = models.DateTimeField(_('timestamp'), default=timezone.now)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'patient_timeline'
        verbose_name = _('Patient Timeline')
        verbose_name_plural = _('Patient Timeline')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['patient', 'timestamp']),
            models.Index(fields=['event_type']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"{self.patient} - {self.title} ({self.timestamp})"
