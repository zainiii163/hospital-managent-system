"""
Smart notifications engine for appointment reminders, lab alerts, and prescription refills.
"""
from django.utils import timezone
from django.contrib.auth import get_user_model

User = get_user_model()


class NotificationEngine:
    """Central engine for triggering role-aware notifications."""

    @staticmethod
    def send_appointment_reminders(hours_ahead=24):
        from apps.appointments.models import Appointment
        from apps.dashboard.models import Notification

        window_start = timezone.now()
        window_end = window_start + timezone.timedelta(hours=hours_ahead)
        upcoming = Appointment.objects.filter(
            status__in=['scheduled', 'confirmed'],
            appointment_date__gte=window_start,
            appointment_date__lte=window_end,
        ).select_related('patient__user', 'doctor__user')

        created = 0
        for appt in upcoming:
            patient_user = appt.patient.user
            if Notification.objects.filter(
                user=patient_user,
                title__icontains=appt.appointment_id,
                created_at__gte=window_start - timezone.timedelta(hours=1),
            ).exists():
                continue
            Notification.objects.create(
                user=patient_user,
                title=f'Appointment Reminder: {appt.appointment_id}',
                message=(
                    f'You have an appointment on {appt.appointment_date:%b %d at %H:%M} '
                    f'with Dr. {appt.doctor.user.get_full_name()}.'
                ),
                notification_type='info',
            )
            created += 1
        return created

    @staticmethod
    def send_critical_lab_alerts():
        from apps.laboratory.models import LabResult
        from apps.dashboard.models import Notification

        critical = LabResult.objects.filter(
            is_abnormal=True,
            verified_at__isnull=True,
        ).select_related('lab_request_item__lab_request__patient__user')

        created = 0
        for result in critical:
            lab_request = result.lab_request_item.lab_request
            patient_user = lab_request.patient.user
            Notification.objects.create(
                user=patient_user,
                title='Critical Lab Result Pending Review',
                message='An abnormal lab result requires immediate medical attention.',
                notification_type='warning',
            )
            for staff in User.objects.filter(role=User.UserRole.LAB_STAFF, is_active=True):
                Notification.objects.create(
                    user=staff,
                    title=f'Critical Result: {lab_request.request_id}',
                    message='Verify and release abnormal lab result to assigned doctor.',
                    notification_type='warning',
                )
                created += 1
            created += 1
        return created

    @staticmethod
    def send_prescription_refill_alerts(days_before=7):
        from apps.patients.models import Prescription
        from apps.dashboard.models import Notification

        threshold = timezone.now().date() + timezone.timedelta(days=days_before)
        expiring = Prescription.objects.filter(
            is_active=True,
            end_date__lte=threshold,
            end_date__gte=timezone.now().date(),
        ).select_related('patient__user')

        created = 0
        for rx in expiring:
            Notification.objects.create(
                user=rx.patient.user,
                title='Prescription Refill Reminder',
                message=f'Your prescription for {rx.medication_name} may need a refill soon.',
                notification_type='info',
            )
            created += 1
        return created

    @staticmethod
    def run_all():
        return {
            'appointment_reminders': NotificationEngine.send_appointment_reminders(),
            'critical_lab_alerts': NotificationEngine.send_critical_lab_alerts(),
            'prescription_refills': NotificationEngine.send_prescription_refill_alerts(),
        }
