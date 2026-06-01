from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.db.models import Count, Sum, Avg, F
from django.utils import timezone
from datetime import datetime, timedelta
from apps.authentication.permissions import IsAdminOrReceptionist
from apps.patients.models import Patient
from apps.appointments.models import Appointment
from apps.doctors.models import Doctor
from apps.billing.models import Invoice
from .models import Report, DashboardWidget, Metric
from .serializers import (
    ReportSerializer,
    DashboardWidgetSerializer,
    MetricSerializer
)


class ReportListCreateView(generics.ListCreateAPIView):
    """List and create reports."""
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['report_type', 'category']
    ordering_fields = ['generated_at']


class ReportDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a report."""
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]


class DashboardWidgetListView(generics.ListAPIView):
    """List dashboard widgets."""
    queryset = DashboardWidget.objects.filter(is_active=True)
    serializer_class = DashboardWidgetSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    ordering = ['position']


class MetricListCreateView(generics.ListCreateAPIView):
    """List and create metrics."""
    queryset = Metric.objects.all()
    serializer_class = MetricSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['category']
    search_fields = ['name', 'code']
    ordering_fields = ['recorded_at']


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrReceptionist])
def dashboard_statistics(request):
    """Get dashboard statistics."""
    today = timezone.now().date()
    this_month = today.replace(day=1)
    last_month = (this_month - timedelta(days=1)).replace(day=1)
    
    stats = {
        'patients': {
            'total': Patient.objects.count(),
            'new_this_month': Patient.objects.filter(created_at__gte=this_month).count(),
        },
        'appointments': {
            'total': Appointment.objects.count(),
            'today': Appointment.objects.filter(appointment_date__date=today).count(),
            'this_month': Appointment.objects.filter(appointment_date__gte=this_month).count(),
            'completed': Appointment.objects.filter(status='completed').count(),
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
    }
    
    return Response(stats)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrReceptionist])
def appointment_analytics(request):
    """Get appointment analytics."""
    date_from = request.query_params.get('date_from')
    date_to = request.query_params.get('date_to')
    
    queryset = Appointment.objects.all()
    
    if date_from:
        queryset = queryset.filter(appointment_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(appointment_date__lte=date_to)
    
    analytics = {
        'total': queryset.count(),
        'by_status': dict(queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')),
        'by_type': dict(queryset.values('appointment_type').annotate(count=Count('id')).values_list('appointment_type', 'count')),
        'completion_rate': round(queryset.filter(status='completed').count() / queryset.count() * 100, 2) if queryset.count() > 0 else 0,
    }
    
    return Response(analytics)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrReceptionist])
def revenue_analytics(request):
    """Get revenue analytics."""
    date_from = request.query_params.get('date_from')
    date_to = request.query_params.get('date_to')
    
    queryset = Invoice.objects.all()
    
    if date_from:
        queryset = queryset.filter(invoice_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(invoice_date__lte=date_to)
    
    analytics = {
        'total_revenue': queryset.aggregate(total=Sum('total_amount'))['total'] or 0,
        'total_collected': queryset.aggregate(total=Sum('amount_paid'))['total'] or 0,
        'average_invoice': queryset.aggregate(avg=Avg('total_amount'))['avg'] or 0,
        'by_status': dict(queryset.values('status').annotate(count=Count('id')).values_list('status', 'count')),
    }
    
    return Response(analytics)
