from django.urls import path
from .views import (
    ReportListCreateView,
    ReportDetailView,
    DashboardWidgetListView,
    MetricListCreateView,
    dashboard_statistics,
    appointment_analytics,
    revenue_analytics
)

app_name = 'analytics'

urlpatterns = [
    path('reports/', ReportListCreateView.as_view(), name='report_list'),
    path('reports/<int:pk>/', ReportDetailView.as_view(), name='report_detail'),
    path('dashboard-widgets/', DashboardWidgetListView.as_view(), name='dashboard_widgets'),
    path('metrics/', MetricListCreateView.as_view(), name='metric_list'),
    path('statistics/dashboard/', dashboard_statistics, name='dashboard_statistics'),
    path('analytics/appointments/', appointment_analytics, name='appointment_analytics'),
    path('analytics/revenue/', revenue_analytics, name='revenue_analytics'),
]
