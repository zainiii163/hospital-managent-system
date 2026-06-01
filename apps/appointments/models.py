from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
import secrets


class Appointment(models.Model):
    """Appointment model for patient-doctor scheduling."""
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]

    TYPE_CHOICES = [
        ('consultation', 'Consultation'),
        ('follow_up', 'Follow-up'),
        ('emergency', 'Emergency'),
        ('surgery', 'Surgery'),
        ('lab_test', 'Lab Test'),
        ('checkup', 'Checkup'),
    ]

    appointment_id = models.CharField(
        _('appointment ID'),
        max_length=30,
        unique=True
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    doctor = models.ForeignKey(
        'doctors.Doctor',
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    appointment_date = models.DateTimeField(_('appointment date'))
    appointment_type = models.CharField(
        _('appointment type'),
        max_length=20,
        choices=TYPE_CHOICES
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled'
    )
    reason = models.TextField(_('reason for visit'))
    symptoms = models.TextField(_('symptoms'), blank=True)
    notes = models.TextField(_('notes'), blank=True)
    is_paid = models.BooleanField(_('paid'), default=False)
    cancellation_reason = models.TextField(
        _('cancellation reason'),
        blank=True
    )
    cancelled_at = models.DateTimeField(
        _('cancelled at'),
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'appointments'
        verbose_name = _('Appointment')
        verbose_name_plural = _('Appointments')
        ordering = ['-appointment_date']
        indexes = [
            models.Index(fields=['appointment_date']),
            models.Index(fields=['status']),
            models.Index(fields=['patient', 'doctor']),
        ]

    def __str__(self):
        return f"{self.appointment_id} - {self.patient} with Dr. {self.doctor}"


class AppointmentFeedback(models.Model):
    """Patient feedback for appointments."""
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    rating = models.IntegerField(_('rating'), choices=[(i, i) for i in range(1, 6)])
    comments = models.TextField(_('comments'), blank=True)
    would_recommend = models.BooleanField(
        _('would recommend'),
        default=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'appointment_feedback'
        verbose_name = _('Appointment Feedback')
        verbose_name_plural = _('Appointment Feedback')

    def __str__(self):
        return f"Feedback for {self.appointment}"


class TimeSlot(models.Model):
    """Time slots for doctor availability and booking."""
    SLOT_STATUS = [
        ('available', 'Available'),
        ('booked', 'Booked'),
        ('blocked', 'Blocked'),
        ('emergency', 'Emergency Only'),
    ]

    slot_id = models.CharField(
        _('slot ID'),
        max_length=30,
        unique=True
    )
    doctor = models.ForeignKey(
        'doctors.Doctor',
        on_delete=models.CASCADE,
        related_name='time_slots'
    )
    date = models.DateField(_('date'))
    start_time = models.TimeField(_('start time'))
    end_time = models.TimeField(_('end time'))
    duration_minutes = models.PositiveIntegerField(
        _('duration in minutes'),
        default=30,
        validators=[MinValueValidator(5), MaxValueValidator(240)]
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=SLOT_STATUS,
        default='available'
    )
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='time_slot'
    )
    is_emergency_slot = models.BooleanField(_('emergency slot'), default=False)
    priority_level = models.IntegerField(
        _('priority level'),
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'time_slots'
        verbose_name = _('Time Slot')
        verbose_name_plural = _('Time Slots')
        ordering = ['date', 'start_time']
        indexes = [
            models.Index(fields=['doctor', 'date', 'status']),
            models.Index(fields=['date', 'status']),
            models.Index(fields=['start_time', 'end_time']),
        ]
        unique_together = ['doctor', 'date', 'start_time', 'end_time']

    def __str__(self):
        return f"{self.doctor} - {self.date} {self.start_time}"

    @property
    def is_available(self):
        """Check if slot is available for booking."""
        return self.status == 'available' and self.appointment is None

    @property
    def is_past(self):
        """Check if slot is in the past."""
        slot_datetime = timezone.make_aware(
            timezone.datetime.combine(self.date, self.end_time)
        )
        return slot_datetime < timezone.now()


class Queue(models.Model):
    """Queue management for appointments."""
    QUEUE_STATUS = [
        ('waiting', 'Waiting'),
        ('called', 'Called'),
        ('in_consultation', 'In Consultation'),
        ('completed', 'Completed'),
        ('skipped', 'Skipped'),
        ('cancelled', 'Cancelled'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('emergency', 'Emergency'),
    ]

    queue_id = models.CharField(
        _('queue ID'),
        max_length=30,
        unique=True
    )
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name='queue'
    )
    queue_number = models.PositiveIntegerField(_('queue number'))
    priority = models.CharField(
        _('priority'),
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='normal'
    )
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=QUEUE_STATUS,
        default='waiting'
    )
    estimated_wait_time = models.PositiveIntegerField(
        _('estimated wait time (minutes)'),
        null=True,
        blank=True
    )
    actual_wait_time = models.PositiveIntegerField(
        _('actual wait time (minutes)'),
        null=True,
        blank=True
    )
    called_at = models.DateTimeField(_('called at'), null=True, blank=True)
    consultation_started_at = models.DateTimeField(
        _('consultation started at'),
        null=True,
        blank=True
    )
    consultation_ended_at = models.DateTimeField(
        _('consultation ended at'),
        null=True,
        blank=True
    )
    notes = models.TextField(_('notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'queues'
        verbose_name = _('Queue')
        verbose_name_plural = _('Queues')
        ordering = ['priority', 'queue_number', 'created_at']
        indexes = [
            models.Index(fields=['appointment', 'status']),
            models.Index(fields=['priority', 'status']),
            models.Index(fields=['queue_number']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Queue {self.queue_number} - {self.appointment}"

    @property
    def wait_duration(self):
        """Calculate actual wait duration if available."""
        if self.called_at and self.created_at:
            return int((self.called_at - self.created_at).total_seconds() / 60)
        return None

    @property
    def consultation_duration(self):
        """Calculate consultation duration if available."""
        if self.consultation_started_at and self.consultation_ended_at:
            return int((self.consultation_ended_at - self.consultation_started_at).total_seconds() / 60)
        return None


class AppointmentReminder(models.Model):
    """Appointment reminders for patients."""
    REMINDER_TYPE = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('push', 'Push Notification'),
        ('whatsapp', 'WhatsApp'),
    ]

    REMINDER_STATUS = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
    ]

    reminder_id = models.CharField(
        _('reminder ID'),
        max_length=30,
        unique=True
    )
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='reminders'
    )
    reminder_type = models.CharField(
        _('reminder type'),
        max_length=20,
        choices=REMINDER_TYPE
    )
    scheduled_at = models.DateTimeField(_('scheduled at'))
    sent_at = models.DateTimeField(_('sent at'), null=True, blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=REMINDER_STATUS,
        default='pending'
    )
    recipient = models.CharField(_('recipient'), max_length=200)
    message = models.TextField(_('message'))
    error_message = models.TextField(_('error message'), blank=True)
    retry_count = models.PositiveIntegerField(_('retry count'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'appointment_reminders'
        verbose_name = _('Appointment Reminder')
        verbose_name_plural = _('Appointment Reminders')
        ordering = ['scheduled_at']
        indexes = [
            models.Index(fields=['appointment', 'status']),
            models.Index(fields=['scheduled_at', 'status']),
            models.Index(fields=['reminder_type']),
        ]

    def __str__(self):
        return f"{self.reminder_type} reminder for {self.appointment}"

    def mark_as_sent(self):
        """Mark reminder as sent."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at'])

    def mark_as_failed(self, error_message):
        """Mark reminder as failed."""
        self.status = 'failed'
        self.error_message = error_message
        self.retry_count += 1
        self.save(update_fields=['status', 'error_message', 'retry_count'])
