from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.authentication.decorators import role_required
from apps.authentication.redirects import get_dashboard_url_for_user
from django.http import JsonResponse
from django.db.models import Count, Sum, Avg, Q, F
from django.utils import timezone
from datetime import datetime, timedelta
from django.contrib.auth import get_user_model
from apps.patients.models import Patient
from apps.appointments.models import Appointment
from apps.doctors.models import Doctor, Department, Specialization
from apps.billing.models import Invoice
from apps.authentication.models import AuditLog
from .models import DashboardLayout, Notification, ActivityLog, SystemHealth

User = get_user_model()


@login_required
def role_based_redirect(request):
    """Redirect user to appropriate dashboard based on role."""
    return redirect(get_dashboard_url_for_user(request.user))


@role_required(User.UserRole.PATIENT)
def patient_dashboard(request):
    """Patient dashboard view."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get patient-specific data
    try:
        patient = Patient.objects.get(user=request.user)
    except Patient.DoesNotExist:
        patient = None
    
    # Get upcoming appointments
    upcoming_appointments = Appointment.objects.filter(
        patient=patient,
        status='scheduled',
        appointment_date__gte=timezone.now()
    ).order_by('appointment_date')[:5] if patient else []
    
    # Get recent medical records
    recent_records = []
    
    # Get billing information
    unpaid_invoices = Invoice.objects.filter(
        patient=patient,
        status__in=['sent', 'partial']
    ).order_by('-invoice_date')[:5] if patient else []
    
    context = {
        'layout': layout,
        'patient': patient,
        'upcoming_appointments': upcoming_appointments,
        'recent_records': recent_records,
        'unpaid_invoices': unpaid_invoices,
        'page_title': 'Patient Dashboard',
    }
    
    return render(request, 'dashboard/patient_dashboard.html', context)


@role_required(User.UserRole.DOCTOR)
def doctor_dashboard(request):
    """Doctor dashboard view."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get doctor-specific data
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        doctor = None
    
    # Get today's appointments
    today = timezone.now().date()
    today_appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__date=today
    ).order_by('appointment_date') if doctor else []
    
    # Get upcoming appointments
    upcoming_appointments = Appointment.objects.filter(
        doctor=doctor,
        status='scheduled',
        appointment_date__gte=today
    ).order_by('appointment_date')[:10] if doctor else []
    
    # Get patient count
    patient_count = Appointment.objects.filter(
        doctor=doctor
    ).values('patient').distinct().count() if doctor else 0
    
    context = {
        'layout': layout,
        'doctor': doctor,
        'today_appointments': today_appointments,
        'upcoming_appointments': upcoming_appointments,
        'patient_count': patient_count,
        'page_title': 'Doctor Dashboard',
    }
    
    return render(request, 'dashboard/doctor_dashboard.html', context)


@role_required(User.UserRole.ADMIN)
def admin_dashboard(request):
    """Admin dashboard view with full analytics."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get dashboard statistics
    stats = get_dashboard_statistics()
    
    # Get recent activity
    recent_activities = ActivityLog.objects.select_related('user').order_by('-created_at')[:10]
    
    # Get unread notifications
    unread_notifications = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).order_by('-created_at')[:5]
    
    context = {
        'layout': layout,
        'stats': stats,
        'recent_activities': recent_activities,
        'unread_notifications': unread_notifications,
        'page_title': 'Admin Dashboard',
    }
    
    return render(request, 'dashboard/admin_dashboard.html', context)


@role_required(User.UserRole.RECEPTIONIST)
def receptionist_dashboard(request):
    """Receptionist dashboard view."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get today's appointments
    today = timezone.now().date()
    today_appointments = Appointment.objects.filter(
        appointment_date__date=today
    ).order_by('appointment_date')
    
    # Recently registered patients
    recent_patients = Patient.objects.filter(
        is_active=True
    ).order_by('-created_at')[:10]
    
    context = {
        'layout': layout,
        'today_appointments': today_appointments,
        'recent_patients': recent_patients,
        'page_title': 'Receptionist Dashboard',
    }
    
    return render(request, 'dashboard/receptionist_dashboard.html', context)


@role_required(User.UserRole.PHARMACIST)
def pharmacist_dashboard(request):
    """Pharmacist dashboard view."""
    from apps.pharmacy.models import Medication, Prescription
    from django.db.models import F

    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )

    pending_prescriptions = Prescription.objects.filter(status='pending').count()
    low_stock = Medication.objects.filter(
        is_active=True,
        stock_quantity__lte=F('minimum_stock'),
    ).count()
    total_medications = Medication.objects.filter(is_active=True).count()

    context = {
        'layout': layout,
        'pending_prescriptions': pending_prescriptions,
        'low_stock_count': low_stock,
        'total_medications': total_medications,
        'page_title': 'Pharmacist Dashboard',
    }

    return render(request, 'dashboard/pharmacist_dashboard.html', context)


@role_required(User.UserRole.LAB_STAFF)
def lab_staff_dashboard(request):
    """Lab staff dashboard view."""
    from apps.laboratory.models import LabRequest, LabTest

    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )

    pending_requests = LabRequest.objects.filter(status='pending').count()
    in_progress = LabRequest.objects.filter(status='in_progress').count()
    total_tests = LabTest.objects.filter(is_active=True).count()
    recent_requests = LabRequest.objects.select_related('patient', 'doctor').order_by('-requested_at')[:10]

    context = {
        'layout': layout,
        'pending_requests': pending_requests,
        'in_progress_count': in_progress,
        'total_tests': total_tests,
        'recent_requests': recent_requests,
        'page_title': 'Lab Staff Dashboard',
    }

    return render(request, 'dashboard/lab_staff_dashboard.html', context)


@login_required
def dashboard_home(request):
    """Main dashboard view."""
    # Get or create dashboard layout
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get dashboard statistics
    stats = get_dashboard_statistics()
    
    # Get recent activity
    recent_activities = ActivityLog.objects.select_related('user').order_by('-created_at')[:10]
    
    # Get unread notifications
    unread_notifications = Notification.objects.filter(
        user=request.user,
        is_read=False
    ).order_by('-created_at')[:5]
    
    context = {
        'layout': layout,
        'stats': stats,
        'recent_activities': recent_activities,
        'unread_notifications': unread_notifications,
        'page_title': 'Dashboard',
    }
    
    return render(request, 'dashboard/dashboard_home.html', context)


@role_required(User.UserRole.ADMIN, User.UserRole.RECEPTIONIST)
def analytics_revenue(request):
    """Revenue analytics view."""
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    revenue_data = get_revenue_analytics(date_from, date_to)
    
    context = {
        'page_title': 'Revenue Analytics',
        'revenue_data': revenue_data,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'dashboard/analytics_revenue.html', context)


@role_required(User.UserRole.ADMIN, User.UserRole.RECEPTIONIST)
def analytics_appointments(request):
    """Appointment analytics view."""
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    appointment_data = get_appointment_analytics(date_from, date_to)
    
    context = {
        'page_title': 'Appointment Analytics',
        'appointment_data': appointment_data,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'dashboard/analytics_appointments.html', context)


@role_required(User.UserRole.ADMIN, User.UserRole.RECEPTIONIST)
def analytics_patients(request):
    """Patient statistics view."""
    patient_data = get_patient_statistics()
    
    context = {
        'page_title': 'Patient Statistics',
        'patient_data': patient_data,
    }
    
    return render(request, 'dashboard/analytics_patients.html', context)


@role_required(User.UserRole.ADMIN)
def analytics_doctors(request):
    """Doctor performance view."""
    doctor_data = get_doctor_performance()
    
    context = {
        'page_title': 'Doctor Performance',
        'doctor_data': doctor_data,
    }
    
    return render(request, 'dashboard/analytics_doctors.html', context)


@role_required(User.UserRole.ADMIN)
def system_health_view(request):
    """System health view."""
    health_data = get_system_health()
    
    context = {
        'page_title': 'System Health',
        'health_data': health_data,
    }
    
    return render(request, 'dashboard/system_health.html', context)


@role_required(User.UserRole.ADMIN)
def activity_logs(request):
    """Activity logs view."""
    logs = ActivityLog.objects.select_related('user').order_by('-created_at')
    
    # Filter by user if specified
    user_id = request.GET.get('user_id')
    if user_id:
        logs = logs.filter(user_id=user_id)
    
    # Filter by date range
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_from:
        logs = logs.filter(created_at__gte=date_from)
    if date_to:
        logs = logs.filter(created_at__lte=date_to)
    
    context = {
        'page_title': 'Activity Logs',
        'logs': logs,
    }
    
    return render(request, 'dashboard/activity_logs.html', context)


@role_required(
    User.UserRole.ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.DOCTOR,
    User.UserRole.PATIENT, User.UserRole.PHARMACIST, User.UserRole.LAB_STAFF,
)
def notifications_view(request):
    """Notifications view."""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'page_title': 'Notifications',
        'notifications': notifications,
    }
    
    return render(request, 'dashboard/notifications.html', context)


@role_required(User.UserRole.ADMIN)
def ai_usage_logs(request):
    """Admin view for AI service usage logs."""
    from apps.ai_services.models import AIServiceLog

    layout, _ = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False},
    )
    logs = AIServiceLog.objects.select_related('user', 'patient').order_by('-created_at')[:200]

    context = {
        'page_title': 'AI Usage Logs',
        'layout': layout,
        'logs': logs,
    }
    return render(request, 'dashboard/ai_usage_logs.html', context)


@login_required
def mark_notification_read(request, notification_id):
    """Mark notification as read."""
    try:
        notification = Notification.objects.get(id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
        return JsonResponse({'success': True})
    except Notification.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Notification not found'}, status=404)


@role_required(
    User.UserRole.ADMIN, User.UserRole.RECEPTIONIST, User.UserRole.DOCTOR,
    User.UserRole.PATIENT, User.UserRole.PHARMACIST, User.UserRole.LAB_STAFF,
)
def settings_view(request):
    """Dashboard settings view."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    if request.method == 'POST':
        layout.theme = request.POST.get('theme', 'light')
        layout.sidebar_collapsed = request.POST.get('sidebar_collapsed') == 'true'
        layout.save()
        return redirect('dashboard:settings')
    
    context = {
        'page_title': 'Dashboard Settings',
        'layout': layout,
    }
    
    return render(request, 'dashboard/settings.html', context)


# Helper functions
def get_dashboard_statistics():
    """Get dashboard statistics."""
    today = timezone.now().date()
    this_month = today.replace(day=1)
    last_month = (this_month - timedelta(days=1)).replace(day=1)
    
    return {
        'patients': {
            'total': Patient.objects.count(),
            'new_this_month': Patient.objects.filter(created_at__gte=this_month).count(),
            'new_today': Patient.objects.filter(created_at__date=today).count(),
        },
        'appointments': {
            'total': Appointment.objects.count(),
            'today': Appointment.objects.filter(appointment_date__date=today).count(),
            'this_month': Appointment.objects.filter(appointment_date__gte=this_month).count(),
            'completed': Appointment.objects.filter(status='completed').count(),
            'pending': Appointment.objects.filter(status='scheduled').count(),
        },
        'doctors': {
            'total': Doctor.objects.count(),
            'active': Doctor.objects.filter(status='active').count(),
        },
        'revenue': {
            'total': Invoice.objects.aggregate(total=Sum('total_amount'))['total'] or 0,
            'this_month': Invoice.objects.filter(invoice_date__gte=this_month).aggregate(total=Sum('total_amount'))['total'] or 0,
            'outstanding': Invoice.objects.filter(status__in=['sent', 'partial']).aggregate(
                total=Sum(F('total_amount') - F('amount_paid'))
            )['total'] or 0,
        },
        'users': {
            'total': User.objects.count(),
            'active': User.objects.filter(is_active=True).count(),
        },
    }


def get_revenue_analytics(date_from=None, date_to=None):
    """Get revenue analytics."""
    queryset = Invoice.objects.all()
    
    if date_from:
        queryset = queryset.filter(invoice_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(invoice_date__lte=date_to)
    
    # Monthly revenue trend
    from django.db.models.functions import ExtractMonth, ExtractYear
    
    monthly_data = queryset.annotate(
        month=ExtractMonth('invoice_date'),
        year=ExtractYear('invoice_date')
    ).values('year', 'month').annotate(
        total=Sum('total_amount'),
        collected=Sum('amount_paid')
    ).order_by('year', 'month')
    
    return {
        'total_revenue': queryset.aggregate(total=Sum('total_amount'))['total'] or 0,
        'total_collected': queryset.aggregate(total=Sum('amount_paid'))['total'] or 0,
        'average_invoice': queryset.aggregate(avg=Avg('total_amount'))['avg'] or 0,
        'outstanding': queryset.aggregate(
            total=Sum(F('total_amount') - F('amount_paid'))
        )['total'] or 0,
        'by_status': dict(queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')),
        'monthly_trend': list(monthly_data),
        'recent_invoices': list(queryset.select_related('patient__user').order_by('-invoice_date')[:10]),
    }


def get_appointment_analytics(date_from=None, date_to=None):
    """Get appointment analytics."""
    queryset = Appointment.objects.all()
    
    if date_from:
        queryset = queryset.filter(appointment_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(appointment_date__lte=date_to)
    
    return {
        'total': queryset.count(),
        'by_status': dict(queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')),
        'by_type': dict(queryset.values('appointment_type').annotate(count=Count('id')).values_list('appointment_type', 'count')),
        'completion_rate': round(queryset.filter(status='completed').count() / queryset.count() * 100, 2) if queryset.count() > 0 else 0,
    }


def get_patient_statistics():
    """Get patient statistics."""
    return {
        'total': Patient.objects.count(),
        'by_gender': dict(Patient.objects.values('gender').annotate(count=Count('id')).values_list('gender', 'count')),
        'by_blood_group': dict(Patient.objects.values('blood_group').annotate(count=Count('id')).values_list('blood_group', 'count')),
        'new_this_month': Patient.objects.filter(created_at__month=timezone.now().month).count(),
        'active_patients': Patient.objects.filter(is_active=True).count(),
    }


def get_doctor_performance():
    """Get doctor performance data."""
    from django.db.models import Case, When, IntegerField, Value
    
    doctors = Doctor.objects.select_related('user', 'department').prefetch_related('specializations').annotate(
        appointment_count=Count('appointments'),
        completed_appointments=Count('appointments', filter=Q(appointments__status='completed')),
        completion_rate=Case(
            When(appointment_count=0, then=Value(0)),
            default=100 * F('completed_appointments') / F('appointment_count'),
            output_field=IntegerField()
        )
    )
    
    avg_rating = doctors.aggregate(avg=Avg('rating'))['avg'] or 0
    
    return {
        'doctors': doctors,
        'total_doctors': doctors.count(),
        'active_doctors': doctors.filter(status='active').count(),
        'avg_rating': round(avg_rating, 1),
    }


def get_system_health():
    """Get system health metrics."""
    return {
        'database_status': 'healthy',
        'cache_status': 'healthy',
        'api_response_time': '120ms',
        'server_uptime': '99.9%',
        'disk_usage': '45%',
        'memory_usage': '62%',
        'active_users': User.objects.filter(is_active=True).count(),
        'recent_errors': AuditLog.objects.filter(action__icontains='error').count(),
    }


@role_required(User.UserRole.ADMIN)
def staff_management(request):
    """Staff management dashboard for admins."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get all users who are NOT patients
    staff_users = User.objects.exclude(role='patient').order_by('-created_at')
    
    # Optional search and filtering
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    
    if search_query:
        staff_users = staff_users.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(username__icontains=search_query)
        )
        
    if role_filter:
        staff_users = staff_users.filter(role=role_filter)
    
    # Get departments and specializations for doctor creation
    departments = Department.objects.filter(is_active=True)
    specializations = Specialization.objects.filter(is_active=True)
        
    context = {
        'page_title': 'Staff Management',
        'layout': layout,
        'staff_users': staff_users,
        'search_query': search_query,
        'role_filter': role_filter,
        'roles': User.UserRole.choices,
        'departments': departments,
        'specializations': specializations,
    }
    
    return render(request, 'dashboard/staff_management.html', context)


@role_required(User.UserRole.ADMIN)
def staff_create(request):
    """Create a new staff member."""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        role = request.POST.get('role', 'receptionist')
        password = request.POST.get('password')
        phone_number = request.POST.get('phone_number', '').strip()
        
        if not all([email, first_name, last_name, role, password]):
            return JsonResponse({'success': False, 'error': 'All fields are required.'}, status=400)
            
        if User.objects.filter(email=email).exists():
            return JsonResponse({'success': False, 'error': 'A user with this email already exists.'}, status=400)
            
        try:
            # Create user
            user = User.objects.create_user(
                username=email,  # Using email as username
                email=email,
                first_name=first_name,
                last_name=last_name,
                role=role,
                phone_number=phone_number,
                password=password,
                is_email_verified=True,  # Admins create verified users
            )
            
            # Create additional profiles if necessary (e.g. Doctor)
            if role == 'doctor':
                import secrets
                doctor_id = f"DOC{secrets.token_hex(4).upper()}"
                license_number = request.POST.get('license_number', f"LIC{secrets.token_hex(4).upper()}")
                qualification = request.POST.get('qualification', 'M.B.B.S')
                department_id = request.POST.get('department')
                specialization_ids = request.POST.getlist('specializations')
                experience_years = request.POST.get('experience_years', 0)
                consultation_fee = request.POST.get('consultation_fee', 0)
                available_from = request.POST.get('available_from')
                available_to = request.POST.get('available_to')
                bio = request.POST.get('bio', '')
                
                # Create doctor profile
                doctor = Doctor.objects.create(
                    user=user,
                    doctor_id=doctor_id,
                    license_number=license_number,
                    qualification=qualification,
                    department_id=department_id if department_id else None,
                    experience_years=int(experience_years) if experience_years else 0,
                    consultation_fee=float(consultation_fee) if consultation_fee else 0,
                    available_from=available_from if available_from else None,
                    available_to=available_to if available_to else None,
                    bio=bio,
                    status='active'
                )
                
                # Add specializations
                if specialization_ids:
                    doctor.specializations.set(specialization_ids)
                
            # Log action
            ActivityLog.objects.create(
                user=request.user,
                action=f"Created staff user: {user.get_full_name()} ({user.role})"
            )
            
            return JsonResponse({'success': True, 'message': 'Staff member created successfully.'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
            
    return JsonResponse({'success': False, 'error': 'Invalid request method.'}, status=400)


@role_required(User.UserRole.ADMIN)
def staff_toggle_status(request, user_id):
    """Toggle a staff member's active status (suspend/activate)."""
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            if user == request.user:
                return JsonResponse({'success': False, 'error': 'You cannot suspend your own account.'}, status=400)
                
            user.is_active = not user.is_active
            user.save()
            
            action_str = "activated" if user.is_active else "suspended"
            ActivityLog.objects.create(
                user=request.user,
                action=f"Admin {action_str} staff user: {user.get_full_name()} ({user.role})"
            )
            
            return JsonResponse({'success': True, 'is_active': user.is_active, 'message': f'Staff member {action_str} successfully.'})
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Staff member not found.'}, status=404)
            
    return JsonResponse({'success': False, 'error': 'Invalid request method.'}, status=400)


@role_required(User.UserRole.ADMIN)
def staff_delete(request, user_id):
    """Delete a staff member."""
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            if user == request.user:
                return JsonResponse({'success': False, 'error': 'You cannot delete your own account.'}, status=400)
                
            name = user.get_full_name()
            role = user.role
            user.delete()
            
            ActivityLog.objects.create(
                user=request.user,
                action=f"Admin deleted staff user: {name} ({role})"
            )
            
            return JsonResponse({'success': True, 'message': 'Staff member deleted successfully.'})
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Staff member not found.'}, status=404)
            
    return JsonResponse({'success': False, 'error': 'Invalid request method.'}, status=400)


@role_required(User.UserRole.ADMIN, User.UserRole.RECEPTIONIST)
def patient_registration(request):
    """Patient registration page for receptionists."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    # Get departments for dropdown
    departments = Department.objects.filter(is_active=True)
    
    context = {
        'page_title': 'Patient Registration',
        'layout': layout,
        'departments': departments,
    }
    
    return render(request, 'dashboard/patient_registration.html', context)


@role_required(User.UserRole.ADMIN, User.UserRole.RECEPTIONIST)
def patient_lookup(request):
    """Patient lookup page for receptionists."""
    layout, created = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False}
    )
    
    search_query = request.GET.get('search', '')
    patients = []
    
    if search_query:
        patients = Patient.objects.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(patient_id__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(user__phone_number__icontains=search_query)
        ).select_related('user').order_by('-created_at')[:50]
    
    context = {
        'page_title': 'Patient Lookup',
        'layout': layout,
        'patients': patients,
        'search_query': search_query,
    }
    
    return render(request, 'dashboard/patient_lookup.html', context)
