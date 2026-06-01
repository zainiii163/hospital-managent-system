from django.db import transaction
from django.utils import timezone
from django.core.cache import cache
from .models import (
    Doctor, DoctorSchedule, DoctorAvailability,
    PatientNote, DoctorReport, DoctorProfileStats
)
from .serializers import (
    DoctorScheduleSerializer,
    DoctorAvailabilitySerializer,
    PatientNoteSerializer,
    DoctorReportSerializer,
    DoctorProfileStatsSerializer
)
from apps.appointments.models import Appointment
from apps.appointments.serializers import AppointmentSerializer
from apps.patients.models import Prescription, MedicalRecord, Patient
from apps.patients.serializers import PrescriptionSerializer, MedicalRecordSerializer


class DoctorService:
    """Service layer for doctor operations."""

    @staticmethod
    def get_doctor_by_user(user):
        """Get doctor profile by user."""
        try:
            return Doctor.objects.select_related('user', 'department').prefetch_related('specializations').get(user=user)
        except Doctor.DoesNotExist:
            return None

    @staticmethod
    def get_doctor_dashboard_data(doctor):
        """Get comprehensive dashboard data for a doctor."""
        cache_key = f'doctor_dashboard_{doctor.id}'
        cached_data = cache.get(cache_key)
        if cached_data:
            return cached_data

        today = timezone.now().date()
        
        # Get today's appointments
        today_appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__date=today
        ).order_by('appointment_date')

        # Get upcoming appointments (next 7 days)
        upcoming_end = today + timezone.timedelta(days=7)
        upcoming_appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__date__gte=today,
            appointment_date__date__lte=upcoming_end,
            status__in=['scheduled', 'confirmed']
        ).order_by('appointment_date')

        # Get recent patients
        recent_patients = Appointment.objects.filter(
            doctor=doctor
        ).select_related('patient').values('patient').distinct()[:10]

        # Get stats
        stats, _ = DoctorProfileStats.objects.get_or_create(doctor=doctor)
        DoctorService._update_doctor_stats(doctor, stats)

        data = {
            'today_appointments': AppointmentSerializer(today_appointments, many=True).data,
            'upcoming_appointments': AppointmentSerializer(upcoming_appointments, many=True).data,
            'recent_patients': list(recent_patients),
            'stats': DoctorProfileStatsSerializer(stats).data,
            'total_today': today_appointments.count(),
            'pending_today': today_appointments.filter(status='scheduled').count(),
            'completed_today': today_appointments.filter(status='completed').count(),
        }

        cache.set(cache_key, data, timeout=300)  # Cache for 5 minutes
        return data

    @staticmethod
    def _update_doctor_stats(doctor, stats):
        """Update doctor statistics."""
        from apps.patients.models import Patient
        
        stats.total_patients = Patient.objects.filter(
            user__appointments__doctor=doctor
        ).distinct().count()
        
        stats.total_appointments = Appointment.objects.filter(doctor=doctor).count()
        stats.completed_appointments = Appointment.objects.filter(
            doctor=doctor,
            status='completed'
        ).count()
        stats.cancelled_appointments = Appointment.objects.filter(
            doctor=doctor,
            status='cancelled'
        ).count()
        stats.total_prescriptions = Prescription.objects.filter(
            doctor=doctor.user
        ).count()
        stats.total_reports = DoctorReport.objects.filter(doctor=doctor).count()
        
        stats.save()

    @staticmethod
    def get_doctor_schedule(doctor, start_date=None, end_date=None):
        """Get doctor schedule with availability exceptions."""
        schedules = DoctorSchedule.objects.filter(doctor=doctor)
        
        availabilities = DoctorAvailability.objects.filter(doctor=doctor)
        if start_date:
            availabilities = availabilities.filter(date__gte=start_date)
        if end_date:
            availabilities = availabilities.filter(date__lte=end_date)
        
        return {
            'weekly_schedule': DoctorScheduleSerializer(schedules, many=True).data,
            'availability_exceptions': DoctorAvailabilitySerializer(availabilities.order_by('date'), many=True).data
        }

    @staticmethod
    @transaction.atomic
    def create_patient_note(doctor, patient, note_type, title, content, is_private=True, is_alert=False):
        """Create a patient note."""
        note = PatientNote.objects.create(
            doctor=doctor,
            patient=patient,
            note_type=note_type,
            title=title,
            content=content,
            is_private=is_private,
            is_alert=is_alert
        )
        return note

    @staticmethod
    @transaction.atomic
    def upload_doctor_report(doctor, patient, report_type, title, description, file, is_confidential=False):
        """Upload a doctor report."""
        report = DoctorReport.objects.create(
            doctor=doctor,
            patient=patient,
            report_type=report_type,
            title=title,
            description=description,
            file=file,
            is_confidential=is_confidential
        )
        return report

    @staticmethod
    def get_patient_history(doctor, patient):
        """Get comprehensive patient history for a doctor."""
        appointments = Appointment.objects.filter(
            doctor=doctor,
            patient=patient
        ).order_by('-appointment_date')
        
        medical_records = MedicalRecord.objects.filter(
            patient=patient,
            doctor=doctor.user
        ).order_by('-visit_date')
        
        prescriptions = Prescription.objects.filter(
            patient=patient,
            doctor=doctor.user
        ).order_by('-created_at')
        
        notes = PatientNote.objects.filter(
            doctor=doctor,
            patient=patient
        ).order_by('-created_at')
        
        reports = DoctorReport.objects.filter(
            doctor=doctor,
            patient=patient
        ).order_by('-report_date', '-created_at')
        
        return {
            'appointments': AppointmentSerializer(appointments, many=True).data,
            'medical_records': MedicalRecordSerializer(medical_records, many=True).data,
            'prescriptions': PrescriptionSerializer(prescriptions, many=True).data,
            'notes': PatientNoteSerializer(notes, many=True).data,
            'reports': DoctorReportSerializer(reports, many=True).data
        }

    @staticmethod
    def get_available_slots(doctor, date):
        """Get available appointment slots for a doctor on a specific date."""
        from datetime import datetime, timedelta
        
        # Check if doctor is available on this date
        weekday = date.strftime('%A').lower()
        
        try:
            schedule = DoctorSchedule.objects.get(
                doctor=doctor,
                day_of_week=weekday,
                is_available=True
            )
        except DoctorSchedule.DoesNotExist:
            return []
        
        # Check for availability exceptions
        try:
            availability = DoctorAvailability.objects.get(
                doctor=doctor,
                date=date
            )
            if availability.status == 'unavailable':
                return []
            elif availability.status == 'emergency_only':
                # Return limited slots
                pass
        except DoctorAvailability.DoesNotExist:
            pass
        
        # Generate time slots
        slots = []
        start_time = datetime.combine(date, schedule.start_time)
        end_time = datetime.combine(date, schedule.end_time)
        slot_duration = timedelta(minutes=30)  # 30-minute slots
        
        current_time = start_time
        while current_time + slot_duration <= end_time:
            slot_end = current_time + slot_duration
            
            # Check if slot is already booked
            is_booked = Appointment.objects.filter(
                doctor=doctor,
                appointment_date__gte=current_time,
                appointment_date__lt=slot_end,
                status__in=['scheduled', 'confirmed', 'in_progress']
            ).exists()
            
            if not is_booked:
                slots.append({
                    'start_time': current_time.time(),
                    'end_time': slot_end.time(),
                    'available': True
                })
            
            current_time = slot_end
        
        return slots

    @staticmethod
    @transaction.atomic
    def set_doctor_availability(doctor, date, status, start_time=None, end_time=None, reason=''):
        """Set doctor availability for a specific date."""
        availability, created = DoctorAvailability.objects.update_or_create(
            doctor=doctor,
            date=date,
            defaults={
                'status': status,
                'start_time': start_time,
                'end_time': end_time,
                'reason': reason
            }
        )
        return availability

    @staticmethod
    def get_doctor_performance_metrics(doctor, days=30):
        """Get doctor performance metrics for a specified period."""
        from datetime import timedelta
        
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        appointments = Appointment.objects.filter(
            doctor=doctor,
            appointment_date__gte=start_date,
            appointment_date__lte=end_date
        )
        
        total = appointments.count()
        completed = appointments.filter(status='completed').count()
        cancelled = appointments.filter(status='cancelled').count()
        no_show = appointments.filter(status='no_show').count()
        
        return {
            'period_days': days,
            'total_appointments': total,
            'completed': completed,
            'cancelled': cancelled,
            'no_show': no_show,
            'completion_rate': round((completed / total * 100) if total > 0 else 0, 2),
            'cancellation_rate': round((cancelled / total * 100) if total > 0 else 0, 2),
            'no_show_rate': round((no_show / total * 100) if total > 0 else 0, 2),
        }
