import random
import string
from django.utils import timezone


def generate_prescription_id():
    """Generate a unique prescription ID."""
    timestamp = timezone.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'RX{timestamp}{random_str}'


def generate_order_number():
    """Generate a unique purchase order number."""
    timestamp = timezone.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'PO{timestamp}{random_str}'


def generate_batch_number():
    """Generate a batch number."""
    timestamp = timezone.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f'B{timestamp}{random_str}'
