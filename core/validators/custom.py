from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
import re


def validate_phone_number(value):
    """
    Validate phone number format.
    """
    pattern = r'^\+?1?\d{9,15}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('Enter a valid phone number (e.g., +1234567890).')
        )


def validate_patient_id(value):
    """
    Validate patient ID format.
    """
    pattern = r'^PTN\d{6}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('Patient ID must be in format PTN followed by 6 digits.')
        )


def validate_doctor_id(value):
    """
    Validate doctor ID format.
    """
    pattern = r'^DOC\d{6}$'
    if not re.match(pattern, value):
        raise ValidationError(
            _('Doctor ID must be in format DOC followed by 6 digits.')
        )


def validate_medical_code(value):
    """
    Validate medical code format.
    """
    if not value or len(value) < 3:
        raise ValidationError(
            _('Medical code must be at least 3 characters long.')
        )


def validate_future_date(value):
    """
    Validate that date is in the future.
    """
    from django.utils import timezone
    if value <= timezone.now().date():
        raise ValidationError(
            _('Date must be in the future.')
        )
