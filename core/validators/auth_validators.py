"""
Authentication validation utilities.
"""
import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_password_strength(password):
    """
    Validate password strength requirements.
    
    Requirements:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    if len(password) < 8:
        raise ValidationError(_("Password must be at least 8 characters long."))
    
    if not re.search(r'[A-Z]', password):
        raise ValidationError(_("Password must contain at least one uppercase letter."))
    
    if not re.search(r'[a-z]', password):
        raise ValidationError(_("Password must contain at least one lowercase letter."))
    
    if not re.search(r'\d', password):
        raise ValidationError(_("Password must contain at least one digit."))
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValidationError(_("Password must contain at least one special character."))
    
    # Check for common passwords
    common_passwords = [
        'password', '12345678', 'qwerty', 'abc123', 'password123',
        'admin', 'letmein', 'welcome', 'monkey', 'dragon'
    ]
    
    if password.lower() in common_passwords:
        raise ValidationError(_("Password is too common. Please choose a stronger password."))


def validate_email_format(email):
    """
    Validate email format.
    """
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_regex, email):
        raise ValidationError(_("Please enter a valid email address."))
    
    return email


def validate_phone_number(phone_number):
    """
    Validate phone number format (international format).
    """
    if not phone_number:
        return phone_number
    
    # Remove all non-digit characters
    digits = re.sub(r'[^\d]', '', phone_number)
    
    # Check if it has reasonable length (10-15 digits)
    if len(digits) < 10 or len(digits) > 15:
        raise ValidationError(_("Please enter a valid phone number."))
    
    return phone_number


def validate_username(username):
    """
    Validate username format.
    
    Requirements:
    - 3-30 characters
    - Only alphanumeric characters, underscores, and hyphens
    - Cannot start or end with underscore or hyphen
    """
    if len(username) < 3:
        raise ValidationError(_("Username must be at least 3 characters long."))
    
    if len(username) > 30:
        raise ValidationError(_("Username cannot exceed 30 characters."))
    
    if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9_-]*[a-zA-Z0-9]$', username):
        raise ValidationError(_("Username can only contain letters, numbers, underscores, and hyphens, and cannot start or end with underscore or hyphen."))
    
    # Check for reserved usernames
    reserved_usernames = [
        'admin', 'root', 'system', 'api', 'www', 'mail',
        'support', 'help', 'info', 'billing', 'account'
    ]
    
    if username.lower() in reserved_usernames:
        raise ValidationError(_("This username is reserved. Please choose another."))
    
    return username


def validate_role(role):
    """
    Validate user role.
    """
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    valid_roles = [choice[0] for choice in User.UserRole.choices]
    
    if role not in valid_roles:
        raise ValidationError(_("Invalid role. Please choose a valid role."))
    
    return role


def validate_date_of_birth(date_of_birth):
    """
    Validate date of birth (must be at least 13 years old).
    """
    from datetime import date
    from django.utils import timezone
    
    today = timezone.now().date()
    age = (today - date_of_birth).days // 365
    
    if age < 13:
        raise ValidationError(_("You must be at least 13 years old to register."))
    
    if age > 120:
        raise ValidationError(_("Please enter a valid date of birth."))
    
    return date_of_birth


def validate_postal_code(postal_code):
    """
    Validate postal code format.
    """
    if not postal_code:
        return postal_code
    
    # Allow alphanumeric postal codes (3-10 characters)
    if not re.match(r'^[a-zA-Z0-9\s-]{3,10}$', postal_code):
        raise ValidationError(_("Please enter a valid postal code."))
    
    return postal_code
