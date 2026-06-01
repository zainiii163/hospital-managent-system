"""
Role-based queryset filtering for DRF viewsets.
"""
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()


def _get_patient_for_user(user):
    from apps.patients.models import Patient
    try:
        return Patient.objects.get(user=user)
    except Patient.DoesNotExist:
        return None


def _get_doctor_for_user(user):
    from apps.doctors.models import Doctor
    try:
        return Doctor.objects.get(user=user)
    except Doctor.DoesNotExist:
        return None


def filter_patients_queryset(user, queryset):
    """Scope patient records by role."""
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.PATIENT:
        return queryset.filter(user=user)
    if user.role == User.UserRole.DOCTOR:
        doctor = _get_doctor_for_user(user)
        if not doctor:
            return queryset.none()
        from apps.appointments.models import Appointment
        patient_ids = Appointment.objects.filter(doctor=doctor).values_list('patient_id', flat=True).distinct()
        return queryset.filter(id__in=patient_ids)
    if user.role == User.UserRole.RECEPTIONIST:
        return queryset.filter(is_active=True)
    if user.role == User.UserRole.PHARMACIST:
        return queryset.filter(is_active=True)
    return queryset.none()


def filter_appointments_queryset(user, queryset):
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.PATIENT:
        patient = _get_patient_for_user(user)
        return queryset.filter(patient=patient) if patient else queryset.none()
    if user.role == User.UserRole.DOCTOR:
        doctor = _get_doctor_for_user(user)
        return queryset.filter(doctor=doctor) if doctor else queryset.none()
    if user.role == User.UserRole.RECEPTIONIST:
        return queryset
    return queryset.none()


def filter_medical_records_queryset(user, queryset):
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.PATIENT:
        patient = _get_patient_for_user(user)
        return queryset.filter(patient=patient) if patient else queryset.none()
    if user.role == User.UserRole.DOCTOR:
        doctor = _get_doctor_for_user(user)
        if not doctor:
            return queryset.none()
        from apps.appointments.models import Appointment
        patient_ids = Appointment.objects.filter(doctor=doctor).values_list('patient_id', flat=True).distinct()
        return queryset.filter(Q(doctor=user) | Q(patient_id__in=patient_ids))
    if user.role == User.UserRole.RECEPTIONIST:
        return queryset.none()
    return queryset.none()


def filter_patient_related_queryset(user, queryset):
    """Filter querysets with a `patient` FK (vitals, allergies, etc.)."""
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.PATIENT:
        patient = _get_patient_for_user(user)
        return queryset.filter(patient=patient) if patient else queryset.none()
    if user.role == User.UserRole.DOCTOR:
        doctor = _get_doctor_for_user(user)
        if not doctor:
            return queryset.none()
        from apps.appointments.models import Appointment
        patient_ids = Appointment.objects.filter(doctor=doctor).values_list('patient_id', flat=True).distinct()
        return queryset.filter(patient_id__in=patient_ids)
    if user.role == User.UserRole.RECEPTIONIST:
        return queryset
    return queryset.none()


def filter_invoices_queryset(user, queryset):
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.RECEPTIONIST:
        return queryset
    if user.role == User.UserRole.PATIENT:
        patient = _get_patient_for_user(user)
        return queryset.filter(patient=patient) if patient else queryset.none()
    return queryset.none()


def filter_lab_requests_queryset(user, queryset):
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.LAB_STAFF:
        return queryset
    if user.role == User.UserRole.DOCTOR:
        doctor = _get_doctor_for_user(user)
        return queryset.filter(doctor=doctor) if doctor else queryset.none()
    if user.role == User.UserRole.PATIENT:
        patient = _get_patient_for_user(user)
        return queryset.filter(patient=patient) if patient else queryset.none()
    return queryset.none()


def filter_prescriptions_pharmacy_queryset(user, queryset):
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.PHARMACIST:
        return queryset
    if user.role == User.UserRole.DOCTOR:
        doctor = _get_doctor_for_user(user)
        return queryset.filter(doctor=doctor) if doctor else queryset.none()
    if user.role == User.UserRole.PATIENT:
        patient = _get_patient_for_user(user)
        return queryset.filter(patient=patient) if patient else queryset.none()
    return queryset.none()


def filter_ai_logs_queryset(user, queryset):
    if user.role == User.UserRole.ADMIN:
        return queryset
    if user.role == User.UserRole.DOCTOR:
        return queryset.filter(user=user)
    if user.role == User.UserRole.PATIENT:
        return queryset.filter(user=user)
    return queryset.none()
