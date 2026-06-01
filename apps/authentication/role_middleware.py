"""
Role-based API middleware to block unauthorized access to endpoints.
This middleware enforces strict role-based access control for API endpoints.
"""
from django.http import JsonResponse
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.exceptions import PermissionDenied

User = get_user_model()


# Role-based endpoint access configuration
ROLE_ENDPOINT_PERMISSIONS = {
    # Admin - Full access to all endpoints
    User.UserRole.ADMIN: {
        'allowed_patterns': ['.*'],  # Regex pattern matching all endpoints
        'blocked_patterns': []
    },
    
    # Doctor - Limited to medical-related endpoints
    User.UserRole.DOCTOR: {
        'allowed_patterns': [
            r'^/api/doctors/.*$',
            r'^/api/appointments/.*$',
            r'^/api/patients/.*$',
            r'^/api/medical-records/.*$',
            r'^/api/prescriptions/.*$',
            r'^/api/lab-requests/.*$',
            r'^/api/ai-services/.*$',
            r'^/api/notifications/.*$',
        ],
        'blocked_patterns': [
            r'^/api/billing/.*$',
            r'^/api/pharmacy/inventory/.*$',
            r'^/api/analytics/.*$',
            r'^/api/users/.*$',
            r'^/api/staff/.*$',
        ]
    },
    
    # Patient - Only their own data
    User.UserRole.PATIENT: {
        'allowed_patterns': [
            r'^/api/patients/.*$',
            r'^/api/appointments/.*$',
            r'^/api/doctors/public/.*$',
            r'^/api/patients/me/.*$',
            r'^/api/appointments/my-appointments/.*$',
            r'^/api/medical-records/my-records/.*$',
            r'^/api/prescriptions/my-prescriptions/.*$',
            r'^/api/lab-results/my-results/.*$',
            r'^/api/billing/my-invoices/.*$',
            r'^/api/ai-services/symptom-checker/.*$',
            r'^/api/notifications/.*$',
        ],
        'blocked_patterns': [
            r'^/api/doctors/.*$',
            r'^/api/patients/list/.*$',
            r'^/api/staff/.*$',
            r'^/api/pharmacy/.*$',
            r'^/api/laboratory/.*$',
            r'^/api/analytics/.*$',
            r'^/api/users/.*$',
        ]
    },
    
    # Receptionist - Front desk operations
    User.UserRole.RECEPTIONIST: {
        'allowed_patterns': [
            r'^/api/patients/.*$',
            r'^/api/appointments/.*$',
            r'^/api/billing/invoices/.*$',
            r'^/api/notifications/.*$',
        ],
        'blocked_patterns': [
            r'^/api/medical-records/.*$',
            r'^/api/prescriptions/.*$',
            r'^/api/pharmacy/inventory/.*$',
            r'^/api/laboratory/.*$',
            r'^/api/ai-services/diagnosis/.*$',
            r'^/api/analytics/.*$',
            r'^/api/users/.*$',
            r'^/api/staff/.*$',
        ]
    },
    
    # Pharmacist - Pharmacy operations only
    User.UserRole.PHARMACIST: {
        'allowed_patterns': [
            r'^/api/pharmacy/.*$',
            r'^/api/prescriptions/.*$',
            r'^/api/notifications/.*$',
        ],
        'blocked_patterns': [
            r'^/api/patients/medical-records/.*$',
            r'^/api/billing/.*$',
            r'^/api/appointments/.*$',
            r'^/api/doctors/.*$',
            r'^/api/laboratory/.*$',
            r'^/api/analytics/.*$',
            r'^/api/users/.*$',
            r'^/api/staff/.*$',
        ]
    },
    
    # Lab Staff - Laboratory operations only
    User.UserRole.LAB_STAFF: {
        'allowed_patterns': [
            r'^/api/laboratory/.*$',
            r'^/api/lab-requests/.*$',
            r'^/api/lab-results/.*$',
            r'^/api/notifications/.*$',
        ],
        'blocked_patterns': [
            r'^/api/prescriptions/.*$',
            r'^/api/billing/.*$',
            r'^/api/patients/medical-records/.*$',
            r'^/api/appointments/.*$',
            r'^/api/doctors/.*$',
            r'^/api/pharmacy/.*$',
            r'^/api/analytics/.*$',
            r'^/api/users/.*$',
            r'^/api/staff/.*$',
        ]
    },
}


class RoleBasedAccessMiddleware:
    """
    Middleware to enforce role-based access control for API endpoints.
    Blocks unauthorized API access even if URL is manually called.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Only apply to API endpoints
        if not request.path.startswith('/api/'):
            return self.get_response(request)
        
        # Skip authentication endpoints
        if request.path.startswith('/api/auth/'):
            return self.get_response(request)
        
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return self.get_response(request)
        
        # Get user role
        user_role = request.user.role
        
        # Get permissions for this role
        role_permissions = ROLE_ENDPOINT_PERMISSIONS.get(user_role)
        
        if not role_permissions:
            # If role not configured, deny access
            return JsonResponse(
                {
                    'error': 'Access denied',
                    'message': 'Your role does not have API access configured',
                    'role': user_role
                },
                status=403
            )
        
        # Check if endpoint is allowed for this role
        if not self._is_endpoint_allowed(request.path, role_permissions):
            # Log the unauthorized access attempt
            self._log_unauthorized_access(request, user_role)
            
            return JsonResponse(
                {
                    'error': 'Access denied',
                    'message': f'Users with role {user_role} are not authorized to access this endpoint',
                    'endpoint': request.path,
                    'role': user_role
                },
                status=403
            )
        
        return self.get_response(request)
    
    def _is_endpoint_allowed(self, path, role_permissions):
        """
        Check if the endpoint is allowed for the role based on patterns.
        """
        import re
        
        # First check if endpoint is explicitly blocked
        for blocked_pattern in role_permissions['blocked_patterns']:
            if re.match(blocked_pattern, path):
                return False
        
        # Then check if endpoint is allowed
        for allowed_pattern in role_permissions['allowed_patterns']:
            if re.match(allowed_pattern, path):
                return True
        
        # If no patterns match, deny access (except for admin which has '.*' pattern)
        return False
    
    def _log_unauthorized_access(self, request, user_role):
        """
        Log unauthorized access attempts for security monitoring.
        """
        from apps.authentication.models import AuditLog
        from django.utils import timezone
        
        try:
            AuditLog.objects.create(
                user=request.user,
                action='unauthorized_api_access',
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                details={
                    'endpoint': request.path,
                    'method': request.method,
                    'role': user_role,
                    'query_params': dict(request.GET),
                },
                status='denied',
                error_message='Role-based access denied'
            )
        except Exception:
            # Don't break the request if logging fails
            pass
    
    def _get_client_ip(self, request):
        """
        Get client IP address from request.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class QuerySetFilteringMixin:
    """
    Mixin for ViewSets to automatically filter querysets based on user role.
    This ensures users only see data they're allowed to access.
    """
    
    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        user_role = user.role
        
        # Admin sees everything
        if user_role == User.UserRole.ADMIN:
            return queryset
        
        # Doctor filtering
        elif user_role == User.UserRole.DOCTOR:
            return self._filter_for_doctor(queryset, user)
        
        # Patient filtering
        elif user_role == User.UserRole.PATIENT:
            return self._filter_for_patient(queryset, user)
        
        # Receptionist filtering
        elif user_role == User.UserRole.RECEPTIONIST:
            return self._filter_for_receptionist(queryset, user)
        
        # Pharmacist filtering
        elif user_role == User.UserRole.PHARMACIST:
            return self._filter_for_pharmacist(queryset, user)
        
        # Lab Staff filtering
        elif user_role == User.UserRole.LAB_STAFF:
            return self._filter_for_lab_staff(queryset, user)
        
        return queryset.none()  # Deny access by default
    
    def _filter_for_doctor(self, queryset, user):
        """Filter queryset for doctor - see assigned patients and their data."""
        from apps.doctors.models import Doctor
        
        try:
            doctor = Doctor.objects.get(user=user)
            # Filter to doctor's assigned patients
            if hasattr(queryset.model, 'patient'):
                return queryset.filter(patient__in=doctor.patients.all())
            elif hasattr(queryset.model, 'doctor'):
                return queryset.filter(doctor=doctor)
            elif hasattr(queryset.model, 'user') and queryset.model.__name__ == 'Patient':
                return queryset.filter(id__in=doctor.patients.values_list('id', flat=True))
        except Doctor.DoesNotExist:
            pass
        
        return queryset.none()
    
    def _filter_for_patient(self, queryset, user):
        """Filter queryset for patient - only see their own data."""
        from apps.patients.models import Patient
        
        try:
            patient = Patient.objects.get(user=user)
            if hasattr(queryset.model, 'patient'):
                return queryset.filter(patient=patient)
            elif hasattr(queryset.model, 'user'):
                return queryset.filter(user=user)
            elif queryset.model.__name__ == 'Patient':
                return queryset.filter(id=patient.id)
        except Patient.DoesNotExist:
            pass
        
        return queryset.none()
    
    def _filter_for_receptionist(self, queryset, user):
        """Filter queryset for receptionist - limited patient access."""
        # Receptionists can see basic patient info but not medical records
        if queryset.model.__name__ in ['MedicalRecord', 'PrescriptionDetail']:
            return queryset.none()
        return queryset
    
    def _filter_for_pharmacist(self, queryset, user):
        """Filter queryset for pharmacist - pharmacy and prescriptions only."""
        # Pharmacists can't see patient medical records
        if queryset.model.__name__ in ['MedicalRecord', 'Appointment']:
            return queryset.none()
        return queryset
    
    def _filter_for_lab_staff(self, queryset, user):
        """Filter queryset for lab staff - lab operations only."""
        # Lab staff can't see prescriptions or billing
        if queryset.model.__name__ in ['Prescription', 'Invoice']:
            return queryset.none()
        return queryset


class ObjectLevelPermissionMixin:
    """
    Mixin for ViewSets to enforce object-level permissions.
    Ensures users can only modify objects they own or are assigned to.
    """
    
    def perform_create(self, serializer):
        """Override to set owner/assigned fields based on role."""
        user = self.request.user
        user_role = user.role
        
        # Set user as creator/owner
        if hasattr(serializer.Meta.model, 'created_by'):
            serializer.save(created_by=user)
        elif hasattr(serializer.Meta.model, 'user'):
            serializer.save(user=user)
        else:
            serializer.save()
    
    def perform_update(self, serializer):
        """Check if user can update this object."""
        obj = self.get_object()
        user = self.request.user
        
        if not self._has_object_permission(user, obj, 'update'):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to modify this object")
        
        serializer.save()
    
    def perform_destroy(self, instance):
        """Check if user can delete this object."""
        user = self.request.user
        
        if not self._has_object_permission(user, instance, 'delete'):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to delete this object")
        
        instance.delete()
    
    def _has_object_permission(self, user, obj, action):
        """Check if user has permission for this object."""
        user_role = user.role
        
        # Admin can do anything
        if user_role == User.UserRole.ADMIN:
            return True
        
        # Owner can modify their own objects
        if hasattr(obj, 'user') and obj.user == user:
            return True
        
        if hasattr(obj, 'created_by') and obj.created_by == user:
            return True
        
        # Doctor can modify their assigned patients' records
        if user_role == User.UserRole.DOCTOR:
            from apps.doctors.models import Doctor
            try:
                doctor = Doctor.objects.get(user=user)
                if hasattr(obj, 'patient'):
                    return obj.patient in doctor.patients.all()
                if hasattr(obj, 'doctor'):
                    return obj.doctor == doctor
            except Doctor.DoesNotExist:
                pass
        
        # Patient can only modify their own data (read-only for most)
        if user_role == User.UserRole.PATIENT:
            from apps.patients.models import Patient
            try:
                patient = Patient.objects.get(user=user)
                if hasattr(obj, 'patient'):
                    return obj.patient == patient and action in ['update']  # Limited actions
            except Patient.DoesNotExist:
                pass
        
        return False
