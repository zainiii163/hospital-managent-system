from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from apps.authentication.decorators import role_required
from apps.dashboard.models import DashboardLayout
from .services import AnalyticsService, InventoryService, StockAlertService

User = get_user_model()


def _pharmacy_layout(request):
    layout, _ = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False},
    )
    return {'layout': layout}


@role_required(User.UserRole.PHARMACIST)
def pharmacy_dashboard(request):
    """Render pharmacy dashboard."""
    return render(request, 'pharmacy/dashboard.html', _pharmacy_layout(request))


@role_required(User.UserRole.PHARMACIST)
def pharmacy_inventory(request):
    """Render pharmacy inventory management page."""
    return render(request, 'pharmacy/inventory.html', _pharmacy_layout(request))


@role_required(User.UserRole.PHARMACIST)
def pharmacy_prescriptions(request):
    """Render pharmacy prescriptions management page."""
    return render(request, 'pharmacy/prescriptions.html', _pharmacy_layout(request))


@role_required(User.UserRole.PHARMACIST)
def pharmacy_analytics(request):
    """Render pharmacy analytics page."""
    return render(request, 'pharmacy/analytics.html', _pharmacy_layout(request))


@role_required(User.UserRole.PHARMACIST)
def get_dashboard_stats(request):
    """API endpoint for dashboard statistics (frontend use)."""
    stats = AnalyticsService.get_dashboard_statistics()
    return JsonResponse(stats)


@role_required(User.UserRole.PHARMACIST)
def get_inventory_stats(request):
    """API endpoint for inventory statistics (frontend use)."""
    stats = InventoryService.get_stock_summary()
    return JsonResponse(stats)


@role_required(User.UserRole.PHARMACIST)
def get_alert_stats(request):
    """API endpoint for alert statistics (frontend use)."""
    stats = StockAlertService.get_alert_summary()
    return JsonResponse(stats)
