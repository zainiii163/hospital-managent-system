from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta
from .models import Appointment, TimeSlot, Queue, AppointmentReminder
import secrets


class AppointmentService:
    """Service for appointment management with smart scheduling logic."""

    @staticmethod
    def generate_appointment_id():
        """Generate unique appointment ID."""
        return f"APT{secrets.token_hex(8).upper()}"

    @staticmethod
    def validate_slot_availability(doctor, date, start_time, end_time):
        """
        Validate if a time slot is available for booking.
        Prevents double booking.
        """
        # Check for overlapping appointments
        new_start = timezone.make_aware(datetime.combine(date, start_time))
        new_end = timezone.make_aware(datetime.combine(date, end_time))
        
        overlapping = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__date=date,
            status__in=['scheduled', 'confirmed', 'in_progress'],
            appointment_date__lt=new_end,
            appointment_date__gt=new_start - timedelta(minutes=30)
        )

        if overlapping.exists():
            raise ValidationError("Time slot is already booked.")

        return True

    @staticmethod
    def validate_doctor_availability(doctor, date, time):
        """
        Validate if doctor is available at the given date and time.
        Checks weekly schedule and specific date availability.
        """
        from apps.doctors.models import DoctorSchedule, DoctorAvailability

        # Check specific date availability
        try:
            availability = DoctorAvailability.objects.get(
                doctor=doctor,
                date=date
            )
            if availability.status == 'unavailable':
                raise ValidationError("Doctor is not available on this date.")
            if availability.status == 'emergency_only':
                raise ValidationError("This slot is for emergencies only.")
            if availability.start_time and availability.end_time:
                if not (availability.start_time <= time <= availability.end_time):
                    raise ValidationError("Time is outside doctor's available hours.")
        except DoctorAvailability.DoesNotExist:
            pass  # No specific availability set, check weekly schedule

        # Check weekly schedule
        day_name = date.strftime('%A').lower()
        try:
            schedule = DoctorSchedule.objects.get(
                doctor=doctor,
                day_of_week=day_name,
                is_available=True
            )
            if not (schedule.start_time <= time <= schedule.end_time):
                raise ValidationError("Time is outside doctor's scheduled hours.")
        except DoctorSchedule.DoesNotExist:
            raise ValidationError("Doctor is not scheduled on this day.")

        return True

    @staticmethod
    def validate_appointment_time(appointment_date):
        """
        Validate appointment time constraints.
        - Cannot book in the past
        - Must book at least 1 hour in advance
        - Cannot book more than 90 days in advance
        """
        now = timezone.now()
        min_advance = timedelta(hours=1)
        max_advance = timedelta(days=90)

        if appointment_date < now + min_advance:
            raise ValidationError("Appointments must be booked at least 1 hour in advance.")

        if appointment_date > now + max_advance:
            raise ValidationError("Appointments cannot be booked more than 90 days in advance.")

        return True

    @staticmethod
    def check_patient_conflicts(patient, doctor, appointment_date):
        """
        Check if patient has any conflicting appointments.
        Prevents double booking for the same patient.
        """
        conflicting = Appointment.objects.filter(
            patient=patient,
            appointment_date__date=appointment_date.date(),
            status__in=['scheduled', 'confirmed', 'in_progress']
        ).exclude(doctor=doctor)

        if conflicting.exists():
            raise ValidationError("Patient already has an appointment on this date.")

        return True

    @staticmethod
    @transaction.atomic
    def create_appointment(patient, doctor, appointment_date, appointment_type,
                          reason, symptoms=None, notes=None, is_emergency=False):
        """
        Create a new appointment with comprehensive validation.
        """
        # Validate appointment time
        AppointmentService.validate_appointment_time(appointment_date)

        # Validate doctor availability
        AppointmentService.validate_doctor_availability(
            doctor,
            appointment_date.date(),
            appointment_date.time()
        )

        # Validate slot availability
        AppointmentService.validate_slot_availability(
            doctor,
            appointment_date.date(),
            appointment_date.time(),
            (appointment_date + timedelta(minutes=30)).time()
        )

        # Check patient conflicts
        AppointmentService.check_patient_conflicts(patient, doctor, appointment_date)

        # Create appointment
        appointment = Appointment.objects.create(
            appointment_id=AppointmentService.generate_appointment_id(),
            patient=patient,
            doctor=doctor,
            appointment_date=appointment_date,
            appointment_type=appointment_type,
            status='scheduled',
            reason=reason,
            symptoms=symptoms or '',
            notes=notes or ''
        )

        # Create or link time slot
        time_slot = AppointmentService._create_or_link_time_slot(
            appointment, doctor, appointment_date, is_emergency
        )

        # Schedule reminders
        AppointmentService.schedule_reminders(appointment)

        return appointment

    @staticmethod
    def _create_or_link_time_slot(appointment, doctor, appointment_date, is_emergency):
        """Create or link a time slot for the appointment."""
        start_time = appointment_date.time()
        end_time = (appointment_date + timedelta(minutes=30)).time()

        # Try to find existing slot
        try:
            slot = TimeSlot.objects.get(
                doctor=doctor,
                date=appointment_date.date(),
                start_time=start_time,
                end_time=end_time,
                status='available'
            )
            slot.status = 'booked'
            slot.appointment = appointment
            slot.save()
            return slot
        except TimeSlot.DoesNotExist:
            # Create new slot
            slot = TimeSlot.objects.create(
                slot_id=f"TS{secrets.token_hex(8).upper()}",
                doctor=doctor,
                date=appointment_date.date(),
                start_time=start_time,
                end_time=end_time,
                duration_minutes=30,
                status='booked',
                appointment=appointment,
                is_emergency_slot=is_emergency,
                priority_level=10 if is_emergency else 0
            )
            return slot

    @staticmethod
    def schedule_reminders(appointment):
        """
        Schedule appointment reminders.
        - 24 hours before
        - 2 hours before
        """
        reminder_times = [
            (appointment.appointment_date - timedelta(hours=24), '24 hours'),
            (appointment.appointment_date - timedelta(hours=2), '2 hours'),
        ]

        for scheduled_time, label in reminder_times:
            if scheduled_time > timezone.now():
                recipient = appointment.patient.user.email
                message = (
                    f"Reminder: You have an appointment with "
                    f"Dr. {appointment.doctor.user.get_full_name()} "
                    f"on {appointment.appointment_date.strftime('%B %d, %Y at %I:%M %p')}"
                )

                AppointmentReminder.objects.create(
                    reminder_id=f"RM{secrets.token_hex(8).upper()}",
                    appointment=appointment,
                    reminder_type='email',
                    scheduled_at=scheduled_time,
                    recipient=recipient,
                    message=message,
                    status='pending'
                )

    @staticmethod
    @transaction.atomic
    def cancel_appointment(appointment, reason):
        """
        Cancel an appointment and release the time slot.
        """
        if appointment.status in ['completed', 'cancelled']:
            raise ValidationError("Cannot cancel a completed or already cancelled appointment.")

        appointment.status = 'cancelled'
        appointment.cancellation_reason = reason
        appointment.cancelled_at = timezone.now()
        appointment.save()

        # Release time slot
        if hasattr(appointment, 'time_slot') and appointment.time_slot:
            appointment.time_slot.status = 'available'
            appointment.time_slot.appointment = None
            appointment.time_slot.save()

        # Cancel queue entry if exists
        if hasattr(appointment, 'queue') and appointment.queue:
            appointment.queue.status = 'cancelled'
            appointment.queue.save()

        # Cancel pending reminders
        appointment.reminders.filter(status='pending').update(status='failed')

        return appointment

    @staticmethod
    @transaction.atomic
    def reschedule_appointment(appointment, new_date):
        """
        Reschedule an appointment to a new date/time.
        """
        if appointment.status in ['completed', 'cancelled']:
            raise ValidationError("Cannot reschedule a completed or cancelled appointment.")

        # Store old date for comparison
        old_date = appointment.appointment_date

        # Validate new date
        AppointmentService.validate_appointment_time(new_date)
        AppointmentService.validate_doctor_availability(
            appointment.doctor,
            new_date.date(),
            new_date.time()
        )
        AppointmentService.validate_slot_availability(
            appointment.doctor,
            new_date.date(),
            new_date.time(),
            (new_date + timedelta(minutes=30)).time()
        )

        # Release old time slot
        if hasattr(appointment, 'time_slot') and appointment.time_slot:
            appointment.time_slot.status = 'available'
            appointment.time_slot.appointment = None
            appointment.time_slot.save()

        # Update appointment
        appointment.appointment_date = new_date
        appointment.status = 'scheduled'
        appointment.save()

        # Create new time slot
        AppointmentService._create_or_link_time_slot(
            appointment,
            appointment.doctor,
            new_date,
            appointment.appointment_type == 'emergency'
        )

        # Reschedule reminders
        appointment.reminders.filter(status='pending').delete()
        AppointmentService.schedule_reminders(appointment)

        return appointment

    @staticmethod
    def get_available_slots(doctor, date, duration_minutes=30):
        """
        Get available time slots for a doctor on a specific date.
        """
        from apps.doctors.models import DoctorSchedule, DoctorAvailability

        # Check specific availability
        try:
            availability = DoctorAvailability.objects.get(doctor=doctor, date=date)
            if availability.status == 'unavailable':
                return []
            start_time = availability.start_time or timezone.time(9, 0)
            end_time = availability.end_time or timezone.time(17, 0)
        except DoctorAvailability.DoesNotExist:
            # Get weekly schedule
            day_name = date.strftime('%A').lower()
            try:
                schedule = DoctorSchedule.objects.get(
                    doctor=doctor,
                    day_of_week=day_name,
                    is_available=True
                )
                start_time = schedule.start_time
                end_time = schedule.end_time
            except DoctorSchedule.DoesNotExist:
                return []

        # Generate time slots
        slots = []
        current = datetime.combine(date, start_time)
        end = datetime.combine(date, end_time)

        while current + timedelta(minutes=duration_minutes) <= end:
            slot_end = current + timedelta(minutes=duration_minutes)
            
            # Check if slot is available
            is_available = not Appointment.objects.filter(
                doctor=doctor,
                appointment_date__gte=current,
                appointment_date__lt=slot_end,
                status__in=['scheduled', 'confirmed', 'in_progress']
            ).exists()

            if is_available:
                slots.append({
                    'start_time': current.time(),
                    'end_time': slot_end.time(),
                    'available': True
                })

            current = slot_end

        return slots

    @staticmethod
    def get_doctor_appointments(doctor, date, status=None):
        """
        Get appointments for a doctor on a specific date.
        """
        queryset = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__date=date
        )

        if status:
            queryset = queryset.filter(status=status)

        return queryset.order_by('appointment_date')


class QueueService:
    """Service for queue management with prediction logic."""

    PRIORITY_WEIGHTS = {
        'emergency': 0,
        'high': 1,
        'normal': 2,
        'low': 3
    }

    @staticmethod
    def generate_queue_id():
        """Generate unique queue ID."""
        return f"Q{secrets.token_hex(8).upper()}"

    @staticmethod
    @transaction.atomic
    def add_to_queue(appointment, priority='normal'):
        """
        Add an appointment to the queue with automatic queue number assignment.
        """
        doctor = appointment.doctor

        # Get current queue number for this doctor
        last_queue = Queue.objects.filter(
            appointment__doctor=doctor,
            created_at__date=timezone.now().date()
        ).order_by('-queue_number').first()

        queue_number = (last_queue.queue_number + 1) if last_queue else 1

        # Calculate estimated wait time
        estimated_wait = QueueService._calculate_wait_time(doctor, priority)

        queue = Queue.objects.create(
            queue_id=QueueService.generate_queue_id(),
            appointment=appointment,
            queue_number=queue_number,
            priority=priority,
            status='waiting',
            estimated_wait_time=estimated_wait
        )

        return queue

    @staticmethod
    def _calculate_wait_time(doctor, priority):
        """
        Calculate estimated wait time based on:
        - Number of patients ahead in queue
        - Average consultation time for the doctor
        - Priority level
        """
        from apps.doctors.models import DoctorProfileStats

        # Get patients ahead in queue
        patients_ahead = Queue.objects.filter(
            appointment__doctor=doctor,
            status__in=['waiting', 'called'],
            created_at__date=timezone.now().date()
        ).count()

        # Get average consultation time (default 15 minutes if no data)
        try:
            stats = DoctorProfileStats.objects.get(doctor=doctor)
            avg_time = 15  # Default 15 minutes
        except DoctorProfileStats.DoesNotExist:
            avg_time = 15

        # Calculate wait time
        base_wait = patients_ahead * avg_time

        # Priority adjustment (emergency patients wait less)
        priority_multiplier = {
            'emergency': 0.3,
            'high': 0.6,
            'normal': 1.0,
            'low': 1.5
        }

        estimated_wait = int(base_wait * priority_multiplier.get(priority, 1.0))

        return max(estimated_wait, 0)

    @staticmethod
    def get_queue_position(queue):
        """
        Get the position of a queue entry in the queue.
        """
        doctor = queue.appointment.doctor
        priority_order = QueueService.PRIORITY_WEIGHTS

        # Get all waiting queues for this doctor
        waiting_queues = Queue.objects.filter(
            appointment__doctor=doctor,
            status='waiting',
            created_at__date=timezone.now().date()
        ).order_by('created_at')

        # Sort by priority
        sorted_queues = sorted(
            waiting_queues,
            key=lambda q: (priority_order.get(q.priority, 2), q.queue_number)
        )

        try:
            position = sorted_queues.index(queue) + 1
            return position
        except ValueError:
            return None

    @staticmethod
    @transaction.atomic
    def call_next_patient(doctor):
        """
        Call the next patient in the queue.
        """
        priority_order = QueueService.PRIORITY_WEIGHTS

        # Get waiting queues for this doctor
        waiting_queues = Queue.objects.filter(
            appointment__doctor=doctor,
            status='waiting',
            created_at__date=timezone.now().date()
        )

        # Sort by priority and queue number
        sorted_queues = sorted(
            waiting_queues,
            key=lambda q: (priority_order.get(q.priority, 2), q.queue_number)
        )

        if not sorted_queues:
            raise ValidationError("No patients waiting in queue.")

        next_queue = sorted_queues[0]

        # Update queue status
        next_queue.status = 'called'
        next_queue.called_at = timezone.now()
        next_queue.save()

        # Update appointment status
        next_queue.appointment.status = 'confirmed'
        next_queue.appointment.save()

        return next_queue

    @staticmethod
    @transaction.atomic
    def start_consultation(queue):
        """
        Mark consultation as started.
        """
        if queue.status != 'called':
            raise ValidationError("Patient must be called first.")

        queue.status = 'in_consultation'
        queue.consultation_started_at = timezone.now()
        queue.actual_wait_time = queue.wait_duration
        queue.save()

        # Update appointment status
        queue.appointment.status = 'in_progress'
        queue.appointment.save()

        return queue

    @staticmethod
    @transaction.atomic
    def complete_consultation(queue, notes=None):
        """
        Mark consultation as completed.
        """
        if queue.status != 'in_consultation':
            raise ValidationError("Consultation must be in progress.")

        queue.status = 'completed'
        queue.consultation_ended_at = timezone.now()
        if notes:
            queue.notes = notes
        queue.save()

        # Update appointment status
        queue.appointment.status = 'completed'
        queue.appointment.save()

        # Update doctor statistics
        QueueService._update_doctor_stats(queue.appointment.doctor)

        return queue

    @staticmethod
    def _update_doctor_stats(doctor):
        """Update doctor's appointment statistics."""
        from apps.doctors.models import DoctorProfileStats

        stats, created = DoctorProfileStats.objects.get_or_create(
            doctor=doctor,
            defaults={
                'total_appointments': 0,
                'completed_appointments': 0
            }
        )

        stats.total_appointments = Appointment.objects.filter(
            doctor=doctor
        ).count()

        stats.completed_appointments = Appointment.objects.filter(
            doctor=doctor,
            status='completed'
        ).count()

        stats.save()

    @staticmethod
    def predict_queue_wait_time(doctor, priority='normal'):
        """
        Predict wait time for a new patient joining the queue.
        """
        # Get current queue statistics
        waiting_count = Queue.objects.filter(
            appointment__doctor=doctor,
            status='waiting',
            created_at__date=timezone.now().date()
        ).count()

        # Calculate average consultation time from recent history
        recent_queues = Queue.objects.filter(
            appointment__doctor=doctor,
            status='completed',
            consultation_ended_at__gte=timezone.now() - timedelta(days=7)
        )

        if recent_queues.exists():
            avg_consultation = sum(
                q.consultation_duration for q in recent_queues
                if q.consultation_duration
            ) / recent_queues.count()
        else:
            avg_consultation = 15  # Default 15 minutes

        # Predict wait time
        priority_multiplier = {
            'emergency': 0.3,
            'high': 0.6,
            'normal': 1.0,
            'low': 1.5
        }

        predicted_wait = int(waiting_count * avg_consultation * priority_multiplier.get(priority, 1.0))

        return {
            'patients_ahead': waiting_count,
            'average_consultation_time': int(avg_consultation),
            'predicted_wait_minutes': predicted_wait,
            'priority': priority
        }

    @staticmethod
    def get_active_queue(doctor):
        """
        Get the current active queue for a doctor.
        """
        return Queue.objects.filter(
            appointment__doctor=doctor,
            status__in=['waiting', 'called', 'in_consultation'],
            created_at__date=timezone.now().date()
        ).order_by('priority', 'queue_number')


class ReminderService:
    """Service for appointment reminder management."""

    @staticmethod
    def generate_reminder_id():
        """Generate unique reminder ID."""
        return f"RM{secrets.token_hex(8).upper()}"

    @staticmethod
    def schedule_reminder(appointment, reminder_type, scheduled_at, recipient, message):
        """
        Schedule a new reminder.
        """
        return AppointmentReminder.objects.create(
            reminder_id=ReminderService.generate_reminder_id(),
            appointment=appointment,
            reminder_type=reminder_type,
            scheduled_at=scheduled_at,
            recipient=recipient,
            message=message,
            status='pending'
        )

    @staticmethod
    def send_reminder(reminder):
        """
        Send a reminder (placeholder for actual sending logic).
        """
        try:
            # Here you would integrate with email/SMS/push notification services
            # For now, we'll just mark it as sent
            
            reminder.mark_as_sent()
            
            return True, "Reminder sent successfully"
        except Exception as e:
            reminder.mark_as_failed(str(e))
            return False, str(e)

    @staticmethod
    def send_pending_reminders():
        """
        Send all pending reminders that are due.
        """
        now = timezone.now()
        pending_reminders = AppointmentReminder.objects.filter(
            status='pending',
            scheduled_at__lte=now
        )

        sent_count = 0
        failed_count = 0

        for reminder in pending_reminders:
            success, message = ReminderService.send_reminder(reminder)
            if success:
                sent_count += 1
            else:
                failed_count += 1

        return {
            'sent': sent_count,
            'failed': failed_count,
            'total': sent_count + failed_count
        }

    @staticmethod
    def create_default_reminders(appointment):
        """
        Create default reminders for an appointment.
        """
        patient_email = appointment.patient.user.email
        patient_phone = appointment.patient.phone_number

        reminders = []

        # 24-hour email reminder
        reminder_24h = ReminderService.schedule_reminder(
            appointment=appointment,
            reminder_type='email',
            scheduled_at=appointment.appointment_date - timedelta(hours=24),
            recipient=patient_email,
            message=f"Reminder: Your appointment with Dr. {appointment.doctor.user.get_full_name()} is tomorrow at {appointment.appointment_date.strftime('%I:%M %p')}."
        )
        reminders.append(reminder_24h)

        # 2-hour email reminder
        reminder_2h = ReminderService.schedule_reminder(
            appointment=appointment,
            reminder_type='email',
            scheduled_at=appointment.appointment_date - timedelta(hours=2),
            recipient=patient_email,
            message=f"Reminder: Your appointment with Dr. {appointment.doctor.user.get_full_name()} is in 2 hours at {appointment.appointment_date.strftime('%I:%M %p')}."
        )
        reminders.append(reminder_2h)

        # SMS reminder (if phone number available)
        if patient_phone:
            reminder_sms = ReminderService.schedule_reminder(
                appointment=appointment,
                reminder_type='sms',
                scheduled_at=appointment.appointment_date - timedelta(hours=2),
                recipient=patient_phone,
                message=f"Appointment reminder with Dr. {appointment.doctor.user.get_full_name()} at {appointment.appointment_date.strftime('%I:%M %p')}."
            )
            reminders.append(reminder_sms)

        return reminders

    @staticmethod
    def get_reminder_statistics(appointment):
        """
        Get statistics about reminders for an appointment.
        """
        reminders = appointment.reminders.all()

        return {
            'total': reminders.count(),
            'pending': reminders.filter(status='pending').count(),
            'sent': reminders.filter(status='sent').count(),
            'delivered': reminders.filter(status='delivered').count(),
            'failed': reminders.filter(status='failed').count()
        }
