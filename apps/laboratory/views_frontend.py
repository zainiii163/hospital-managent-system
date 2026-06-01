from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.authentication.decorators import role_required
from apps.dashboard.models import DashboardLayout
from .models import LabRequest, LabTest

User = get_user_model()


@role_required(User.UserRole.LAB_STAFF)
def laboratory_dashboard(request):
    """Laboratory staff dashboard."""
    today = timezone.now().date()
    stats = {
        'pending': LabRequest.objects.filter(status='pending').count(),
        'in_progress': LabRequest.objects.filter(status='in_progress').count(),
        'completed_today': LabRequest.objects.filter(
            status='completed',
            completed_at__date=today,
        ).count(),
        'total_tests': LabTest.objects.filter(is_active=True).count(),
    }
    recent_requests = LabRequest.objects.select_related(
        'patient__user', 'doctor__user'
    ).order_by('-requested_at')[:15]

    layout, _ = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False},
    )

@role_required(User.UserRole.LAB_STAFF)
def laboratory_requests_page(request):
    """Lab test orders and sample collection page."""
    requests_qs = LabRequest.objects.select_related(
        'patient__user', 'doctor__user'
    ).order_by('-requested_at')

    layout, _ = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False},
    )

    return render(request, 'laboratory/requests.html', {
        'recent_requests': requests_qs[:50],
        'pending_count': requests_qs.filter(status='pending').count(),
        'page_title': 'Test Orders',
        'layout': layout,
    })


@role_required(User.UserRole.LAB_STAFF)
def laboratory_tests_page(request):
    """Test catalog management page."""
    tests = LabTest.objects.filter(is_active=True).order_by('category', 'name')

    layout, _ = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False},
    )

    return render(request, 'laboratory/tests.html', {
        'tests': tests,
        'page_title': 'Test Catalog',
        'layout': layout,
    })
