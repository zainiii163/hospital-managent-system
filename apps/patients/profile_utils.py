"""
Helpers to ensure every patient user has a linked Patient record.
"""
from datetime import date

from django.contrib.auth import get_user_model

User = get_user_model()


def ensure_patient_profile(user, phone_number=''):
    """
    Create a minimal Patient profile for a patient-role user if missing.
    Returns the Patient instance or None if the user is not a patient.
    """
    from apps.patients.models import Patient

    if not user.is_authenticated or user.role != User.UserRole.PATIENT:
        return None

    existing = Patient.objects.filter(user=user).first()
    if existing:
        return existing

    phone = (phone_number or user.phone_number or '').strip() or '0000000000'
    contact_name = user.get_full_name().strip() or user.email

    from apps.patients.services import PatientService

    service = PatientService()
    return service.register_patient(
        user=user,
        date_of_birth=date(1990, 1, 1),
        gender='other',
        address='To be completed — update your profile',
        phone_number=phone,
        emergency_contact_name=contact_name,
        emergency_contact_phone=phone,
    )
