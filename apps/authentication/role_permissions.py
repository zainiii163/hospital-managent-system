"""
Role-to-Django-Group permission mapping for fine-grained access control.
"""
from django.contrib.auth.models import Group, Permission
from django.contrib.auth import get_user_model

User = get_user_model()

# Maps each role to Django group name and permission codenames (app_label.codename)
ROLE_GROUP_PERMISSIONS = {
    User.UserRole.ADMIN: {
        'group_name': 'Hospital Admin',
        'permissions': [
            'authentication.access_patients',
            'authentication.access_doctors',
            'authentication.access_appointments',
            'authentication.access_pharmacy',
            'authentication.access_laboratory',
            'authentication.access_billing',
            'authentication.access_analytics',
            'authentication.access_ai_admin',
            'authentication.manage_staff',
            'authentication.view_audit_logs',
        ],
    },
    User.UserRole.DOCTOR: {
        'group_name': 'Doctor',
        'permissions': [
            'authentication.access_patients',
            'authentication.access_appointments',
            'authentication.access_laboratory',
        ],
    },
    User.UserRole.PATIENT: {
        'group_name': 'Patient',
        'permissions': [
            'authentication.access_appointments',
            'authentication.access_billing',
        ],
    },
    User.UserRole.RECEPTIONIST: {
        'group_name': 'Receptionist',
        'permissions': [
            'authentication.access_patients',
            'authentication.access_appointments',
            'authentication.access_billing',
        ],
    },
    User.UserRole.PHARMACIST: {
        'group_name': 'Pharmacist',
        'permissions': [
            'authentication.access_pharmacy',
        ],
    },
    User.UserRole.LAB_STAFF: {
        'group_name': 'Lab Staff',
        'permissions': [
            'authentication.access_laboratory',
        ],
    },
}


def _permissions_for_codenames(codenames):
    """Resolve Permission objects from 'app.codename' strings."""
    perms = []
    for full_name in codenames:
        app_label, codename = full_name.split('.', 1)
        try:
            perms.append(Permission.objects.get(content_type__app_label=app_label, codename=codename))
        except Permission.DoesNotExist:
            continue
    return perms


def sync_role_groups():
    """Create/update Django Groups for each role with assigned permissions."""
    for role, config in ROLE_GROUP_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=config['group_name'])
        perms = _permissions_for_codenames(config['permissions'])
        group.permissions.set(perms)
    return len(ROLE_GROUP_PERMISSIONS)


def sync_user_group(user):
    """Assign user to the Django Group matching their role; remove other role groups."""
    role_config = ROLE_GROUP_PERMISSIONS.get(user.role)
    if not role_config:
        return

    role_group_names = {c['group_name'] for c in ROLE_GROUP_PERMISSIONS.values()}
    user.groups.remove(*Group.objects.filter(name__in=role_group_names))
    group = Group.objects.filter(name=role_config['group_name']).first()
    if group:
        user.groups.add(group)

    # Sync is_staff for admin dashboard access
    should_be_staff = user.role == User.UserRole.ADMIN
    if user.is_staff != should_be_staff:
        user.is_staff = should_be_staff
        user.save(update_fields=['is_staff'])
