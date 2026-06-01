"""
TOTP two-factor authentication helpers.
"""
import base64
import io

import pyotp

from django.conf import settings


def generate_totp_secret():
    """Generate a new base32 TOTP secret."""
    return pyotp.random_base32()


def get_totp_uri(user, secret=None):
    """Provisioning URI for authenticator apps."""
    secret = secret or user.totp_secret
    issuer = getattr(settings, 'HOSPITAL_NAME', 'MedCare Hospital')
    return pyotp.totp.TOTP(secret).provisioning_uri(
        name=user.email,
        issuer_name=issuer,
    )


def get_qr_code_base64(user, secret=None):
    """Return a base64 PNG data URI for the TOTP QR code."""
    try:
        import qrcode
    except ImportError:
        return None

    uri = get_totp_uri(user, secret)
    img = qrcode.make(uri)
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    encoded = base64.b64encode(buffer.getvalue()).decode('ascii')
    return f'data:image/png;base64,{encoded}'


def verify_totp(user, code, secret=None):
    """Verify a 6-digit TOTP code (allows 1 window drift)."""
    secret = secret or user.totp_secret
    if not secret or not code:
        return False
    totp = pyotp.TOTP(secret)
    return totp.verify(str(code).strip(), valid_window=1)
