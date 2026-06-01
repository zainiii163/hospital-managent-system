import random
import string
from datetime import datetime, timedelta
from django.utils import timezone


def generate_unique_id(prefix, length=6):
    """
    Generate a unique ID with a given prefix.
    
    Args:
        prefix: The prefix for the ID (e.g., 'PTN' for patient)
        length: The number of random digits/characters
    
    Returns:
        A unique ID string
    """
    random_part = ''.join(random.choices(string.digits, k=length))
    return f"{prefix}{random_part}"


def calculate_age(date_of_birth):
    """
    Calculate age from date of birth.
    
    Args:
        date_of_birth: Date of birth
    
    Returns:
        Age in years
    """
    today = timezone.now().date()
    age = today.year - date_of_birth.year
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        age -= 1
    return age


def format_date(date, format_string='%Y-%m-%d'):
    """
    Format date to string.
    
    Args:
        date: Date object
        format_string: Format string
    
    Returns:
        Formatted date string
    """
    if date:
        return date.strftime(format_string)
    return None


def get_date_range(days_back):
    """
    Get date range for the past N days.
    
    Args:
        days_back: Number of days to go back
    
    Returns:
        Tuple of (start_date, end_date)
    """
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days_back)
    return start_date, end_date


def sanitize_input(text):
    """
    Sanitize user input to prevent XSS.
    
    Args:
        text: Input text
    
    Returns:
        Sanitized text
    """
    import html
    if text:
        return html.escape(text)
    return text


def truncate_text(text, max_length=100):
    """
    Truncate text to maximum length.
    
    Args:
        text: Input text
        max_length: Maximum length
    
    Returns:
        Truncated text
    """
    if text and len(text) > max_length:
        return text[:max_length] + '...'
    return text


def calculate_bmi(weight_kg, height_cm):
    """
    Calculate Body Mass Index (BMI).
    
    Args:
        weight_kg: Weight in kilograms
        height_cm: Height in centimeters
    
    Returns:
        BMI value
    """
    height_m = height_cm / 100
    return weight_kg / (height_m ** 2)
