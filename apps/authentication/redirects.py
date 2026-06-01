"""
Role-based dashboard URLs for post-login redirects and access control.
"""
from django.contrib.auth import get_user_model

User = get_user_model()

ROLE_DASHBOARD_URLS = {
    User.UserRole.ADMIN: '/admin-dashboard/',
    User.UserRole.DOCTOR: '/doctor/dashboard/',
    User.UserRole.PATIENT: '/patient/dashboard/',
    User.UserRole.RECEPTIONIST: '/admin-dashboard/receptionist/',
    User.UserRole.PHARMACIST: '/pharmacy/dashboard/',
    User.UserRole.LAB_STAFF: '/laboratory/',
}


def get_dashboard_url_for_user(user):
    """Return the dashboard URL for the user's role."""
    if user is None or not getattr(user, 'is_authenticated', False):
        return '/login/'
    return ROLE_DASHBOARD_URLS.get(user.role, '/patient/dashboard/')
