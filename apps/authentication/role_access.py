"""
Route-level role access rules for middleware enforcement.

Rules are evaluated longest-prefix-first. Admin always bypasses checks.
"""
from django.contrib.auth import get_user_model

User = get_user_model()
ADMIN = User.UserRole.ADMIN

# Paths that never require authentication or role checks
PUBLIC_PATH_PREFIXES = (
    '/login/',
    '/register/',
    '/logout/',
    '/forgot-password/',
    '/verify-email/',
    '/two-factor/verify/',
    '/admin/',
    '/api/schema/',
    '/api/docs/',
    '/api/redoc/',
    '/static/',
    '/media/',
    '/__debug__/',
)

# API paths exempt from authentication/role middleware (login, register, password reset)
API_PUBLIC_PREFIXES = (
    # Duplicate auth routes mounted under /api/auth/ (legacy/alternate paths)
    '/api/auth/login/',
    '/api/auth/register/',
    '/api/auth/logout/',
    '/api/auth/password-reset/',
    '/api/auth/verify-email/',
    # REST API auth endpoints
    '/api/auth/api/register/',
    '/api/auth/api/login/',
    '/api/auth/api/logout/',
    '/api/auth/api/token/refresh/',
    '/api/auth/api/password/reset/',
    '/api/auth/api/password/reset/confirm/',
    '/api/auth/api/verify-email/',
    # Public booking / website endpoints (no auth required)
    '/api/doctors/public/',
)

# (path_prefix, allowed_roles) — longest match wins
API_ACCESS_RULES = [
    ('/api/analytics/', {ADMIN, User.UserRole.RECEPTIONIST}),
    ('/api/pharmacy/', {ADMIN, User.UserRole.PHARMACIST}),
    ('/api/laboratory/', {ADMIN, User.UserRole.LAB_STAFF, User.UserRole.DOCTOR, User.UserRole.PATIENT}),
    ('/api/billing/', {ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.PATIENT}),
    ('/api/appointments/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.RECEPTIONIST, User.UserRole.PATIENT}),
    ('/api/doctors/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.RECEPTIONIST, User.UserRole.PATIENT, User.UserRole.PHARMACIST}),
    ('/api/patients/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.RECEPTIONIST, User.UserRole.PATIENT, User.UserRole.PHARMACIST}),
    ('/api/notifications/', {
        ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.DOCTOR,
        User.UserRole.PATIENT, User.UserRole.PHARMACIST, User.UserRole.LAB_STAFF,
    }),
    ('/api/ai-services/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT}),
    ('/api/auth/', {
        ADMIN, User.UserRole.DOCTOR, User.UserRole.RECEPTIONIST,
        User.UserRole.PHARMACIST, User.UserRole.LAB_STAFF, User.UserRole.PATIENT,
    }),
]

FRONTEND_ACCESS_RULES = [
    ('/admin-dashboard/staff/', {ADMIN}),
    ('/admin-dashboard/doctors/', {ADMIN}),
    ('/admin-dashboard/system-health/', {ADMIN}),
    ('/admin-dashboard/activity-logs/', {ADMIN}),
    ('/admin-dashboard/ai-logs/', {ADMIN}),
    ('/admin-dashboard/settings/', {ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.DOCTOR,
                                     User.UserRole.PATIENT, User.UserRole.PHARMACIST, User.UserRole.LAB_STAFF}),
    ('/admin-dashboard/notifications/', {
        ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.DOCTOR,
        User.UserRole.PATIENT, User.UserRole.PHARMACIST, User.UserRole.LAB_STAFF,
    }),
    ('/admin-dashboard/receptionist/', {User.UserRole.RECEPTIONIST, ADMIN}),
    ('/admin-dashboard/pharmacist/', {User.UserRole.PHARMACIST, ADMIN}),
    ('/admin-dashboard/lab-staff/', {User.UserRole.LAB_STAFF, ADMIN}),
    ('/admin-dashboard/doctor/', {User.UserRole.DOCTOR, ADMIN}),
    ('/admin-dashboard/patient/', {User.UserRole.PATIENT, ADMIN}),
    ('/admin-dashboard/billing/', {ADMIN, User.UserRole.RECEPTIONIST}),
    ('/admin-dashboard/appointments/', {ADMIN, User.UserRole.RECEPTIONIST}),
    ('/admin-dashboard/patients/', {ADMIN, User.UserRole.RECEPTIONIST}),
    ('/admin-dashboard/patient-registration/', {ADMIN, User.UserRole.RECEPTIONIST}),
    ('/admin-dashboard/patient-lookup/', {ADMIN, User.UserRole.RECEPTIONIST}),
    ('/admin-dashboard/analytics/', {ADMIN}),
    ('/admin-dashboard/', {ADMIN}),
    ('/doctor/', {User.UserRole.DOCTOR, ADMIN}),
    ('/patient/', {User.UserRole.PATIENT, ADMIN}),
    ('/pharmacy/', {User.UserRole.PHARMACIST, ADMIN}),
    ('/laboratory/', {User.UserRole.LAB_STAFF, ADMIN}),
    ('/ai/report-analyzer/', {ADMIN, User.UserRole.DOCTOR}),
    ('/ai/symptom-checker/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT}),
    ('/ai/chatbot/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT}),
    ('/ai/', {ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT}),
]


def _match_rules(path, rules):
    """Return allowed roles for path using longest-prefix match."""
    matched = None
    matched_len = 0
    for prefix, roles in rules:
        if path.startswith(prefix) and len(prefix) > matched_len:
            matched = roles
            matched_len = len(prefix)
    return matched


def is_public_path(path):
    return any(path.startswith(p) for p in PUBLIC_PATH_PREFIXES) or path == '/'


def is_api_public_path(path):
    return any(path.startswith(p) for p in API_PUBLIC_PREFIXES)


def get_allowed_roles_for_api(path):
    return _match_rules(path, API_ACCESS_RULES)


def get_allowed_roles_for_frontend(path):
    return _match_rules(path, FRONTEND_ACCESS_RULES)


def user_has_access(user, path, rules_fn):
    """Check if user role is allowed for the given path."""
    if not user.is_authenticated:
        return False
    if user.role == ADMIN:
        return True
    allowed = rules_fn(path)
    if allowed is None:
        return True
    return user.role in allowed
