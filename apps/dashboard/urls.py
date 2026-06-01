from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('redirect/', views.role_based_redirect, name='role_based_redirect'),
    # Role-based dashboards
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('doctor/', views.doctor_dashboard, name='doctor_dashboard'),
    path('patient/', views.patient_dashboard, name='patient_dashboard'),
    path('receptionist/', views.receptionist_dashboard, name='receptionist_dashboard'),
    path('pharmacist/', views.pharmacist_dashboard, name='pharmacist_dashboard'),
    path('lab-staff/', views.lab_staff_dashboard, name='lab_staff_dashboard'),
    # Admin Dashboard Routes
    path('patients/', views.analytics_patients, name='patients'),
    path('doctors/', views.analytics_doctors, name='doctors'),
    path('appointments/', views.analytics_appointments, name='appointments'),
    path('billing/', views.analytics_revenue, name='billing'),
    path('analytics/', views.analytics_revenue, name='analytics'),
    path('settings/', views.settings_view, name='settings'),
    path('system-health/', views.system_health_view, name='system_health'),
    path('activity-logs/', views.activity_logs, name='activity_logs'),
    path('ai-logs/', views.ai_usage_logs, name='ai_logs'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    # Staff Management Routes
    path('staff/', views.staff_management, name='staff_management'),
    path('staff/create/', views.staff_create, name='staff_create'),
    path('staff/<int:user_id>/toggle-status/', views.staff_toggle_status, name='staff_toggle_status'),
    path('staff/<int:user_id>/delete/', views.staff_delete, name='staff_delete'),
    # Receptionist Routes
    path('patient-registration/', views.patient_registration, name='patient_registration'),
    path('patient-lookup/', views.patient_lookup, name='patient_lookup'),
]
