"""
Custom permissions for role-based access control.
"""
from rest_framework import permissions
from django.contrib.auth import get_user_model

User = get_user_model()


class IsAdminOrReadOnly(permissions.BasePermission):
    """Allow read access to all, write access only to admins."""
    
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.role == User.UserRole.ADMIN


class IsAdmin(permissions.BasePermission):
    """
    Permission to check if user is an admin.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.ADMIN
        )


class IsDoctor(permissions.BasePermission):
    """
    Permission to check if user is a doctor.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.DOCTOR
        )


class IsReceptionist(permissions.BasePermission):
    """
    Permission to check if user is a receptionist.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.RECEPTIONIST
        )


class IsPharmacist(permissions.BasePermission):
    """
    Permission to check if user is a pharmacist.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.PHARMACIST
        )


class IsLabStaff(permissions.BasePermission):
    """
    Permission to check if user is lab staff.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.LAB_STAFF
        )


class IsPatient(permissions.BasePermission):
    """
    Permission to check if user is a patient.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.PATIENT
        )


class IsDoctorOrAdmin(permissions.BasePermission):
    """
    Permission to check if user is doctor or admin.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [User.UserRole.ADMIN, User.UserRole.DOCTOR]
        )


class IsAdminOrReceptionist(permissions.BasePermission):
    """
    Permission to check if user is admin or receptionist.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [User.UserRole.ADMIN, User.UserRole.RECEPTIONIST]
        )


class IsAdminOrPharmacist(permissions.BasePermission):
    """
    Permission to check if user is admin or pharmacist.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [User.UserRole.ADMIN, User.UserRole.PHARMACIST]
        )


class IsAdminOrLabStaff(permissions.BasePermission):
    """
    Permission to check if user is admin or lab staff.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [User.UserRole.ADMIN, User.UserRole.LAB_STAFF]
        )


class IsMedicalStaff(permissions.BasePermission):
    """
    Permission to check if user is medical staff (doctor, pharmacist, lab staff).
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN,
                User.UserRole.DOCTOR,
                User.UserRole.PHARMACIST,
                User.UserRole.LAB_STAFF
            ]
        )


class IsEmailVerified(permissions.BasePermission):
    """
    Permission to check if user's email is verified.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.is_email_verified
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permission to check if user is the resource owner or admin.
    """
    def has_object_permission(self, request, view, obj):
        if request.user.role == User.UserRole.ADMIN:
            return True
        
        # Check if object has a user field
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # Check if object is the user itself
        if isinstance(obj, User):
            return obj == request.user
        
        return False


class IsSameUserOrAdmin(permissions.BasePermission):
    """
    Permission to check if user is accessing their own data or is admin.
    Used for user-related views where the user_id is in the URL.
    """
    def has_permission(self, request, view):
        if request.user.role == User.UserRole.ADMIN:
            return True
        
        # Get user_id from URL kwargs
        user_id = view.kwargs.get('user_id')
        if user_id:
            return str(request.user.id) == str(user_id)
        
        return True
    
    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.role == User.UserRole.ADMIN


class CanManageUsers(permissions.BasePermission):
    """
    Permission to check if user can manage other users (admin only).
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.ADMIN
        )


class CanViewAuditLogs(permissions.BasePermission):
    """
    Permission to check if user can view audit logs.
    """
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.UserRole.ADMIN
        )


class IsAccountNotLocked(permissions.BasePermission):
    """
    Permission to check if user account is not locked.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return True
        
        return not request.user.is_account_locked()


class IsAdminOrDoctorOrReceptionistOrPatient(permissions.BasePermission):
    """Patients module access."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.DOCTOR,
                User.UserRole.RECEPTIONIST, User.UserRole.PATIENT,
            ]
        )


class IsAdminOrDoctorOrReceptionistOrPatientOrPharmacist(permissions.BasePermission):
    """Patient/doctor lookup for pharmacy workflows."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.DOCTOR,
                User.UserRole.RECEPTIONIST, User.UserRole.PATIENT,
                User.UserRole.PHARMACIST,
            ]
        )


class IsAdminOrDoctorOrReceptionist(permissions.BasePermission):
    """Staff access to appointments and scheduling."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.DOCTOR, User.UserRole.RECEPTIONIST,
            ]
        )


class IsAdminOrDoctorOrPatient(permissions.BasePermission):
    """Appointment access for patients and doctors."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT,
            ]
        )


class IsAdminOrReceptionistOrPatient(permissions.BasePermission):
    """Billing access — receptionist can create, patient can view/pay."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.PATIENT,
            ]
        )


class IsAdminOrLabStaffOrDoctorOrPatient(permissions.BasePermission):
    """Laboratory module access."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.LAB_STAFF,
                User.UserRole.DOCTOR, User.UserRole.PATIENT,
            ]
        )


class IsAdminOrDoctorOrPatientAI(permissions.BasePermission):
    """AI services for doctors and patients."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.UserRole.ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT,
            ]
        )


class CanCreateInvoice(permissions.BasePermission):
    """Receptionist can create invoices; admin full access; no refunds for receptionist."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.role == User.UserRole.ADMIN:
            return True
        if request.user.role == User.UserRole.RECEPTIONIST:
            return request.method in permissions.SAFE_METHODS or request.method == 'POST'
        if request.user.role == User.UserRole.PATIENT:
            return request.method in permissions.SAFE_METHODS
        return False

    def has_object_permission(self, request, view, obj):
        if request.user.role == User.UserRole.ADMIN:
            return True
        if request.user.role == User.UserRole.RECEPTIONIST:
            if request.method in ('PUT', 'PATCH', 'DELETE'):
                return getattr(obj, 'status', None) != 'refunded'
            return True
        if request.user.role == User.UserRole.PATIENT:
            if hasattr(obj, 'patient'):
                from apps.patients.models import Patient
                try:
                    return obj.patient == Patient.objects.get(user=request.user)
                except Patient.DoesNotExist:
                    return False
        return False


class IsMedicalRecordOwnerOrAssigned(permissions.BasePermission):
    """Only assigned doctor or record creator can modify medical records."""
    def has_object_permission(self, request, view, obj):
        if request.user.role == User.UserRole.ADMIN:
            return True
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.user.role == User.UserRole.DOCTOR:
            return getattr(obj, 'doctor_id', None) == request.user.id
        return False


class ReadOnlyForPatient(permissions.BasePermission):
    """Patients get read-only access."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.role == User.UserRole.PATIENT:
            return request.method in permissions.SAFE_METHODS
        return True


class ReadOnlyForPharmacist(permissions.BasePermission):
    """Pharmacists get read-only access on clinical lookup endpoints."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.role == User.UserRole.PHARMACIST:
            return request.method in permissions.SAFE_METHODS
        return True


class CanManageAppointments(permissions.BasePermission):
    """Staff manage appointments; patients can list and book their own."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in [
            User.UserRole.ADMIN,
            User.UserRole.DOCTOR,
            User.UserRole.RECEPTIONIST,
            User.UserRole.PATIENT,
        ]
