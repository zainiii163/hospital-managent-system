from django.urls import path
from apps.dashboard.views import doctor_dashboard
from .views import (
    DepartmentListCreateView,
    DepartmentDetailView,
    SpecializationListCreateView,
    SpecializationDetailView,
    DoctorListCreateView,
    DoctorDetailView,
    DoctorScheduleListCreateView,
    DoctorScheduleDetailView,
    DoctorAvailabilityListCreateView,
    DoctorAvailabilityDetailView,
    PatientNoteListCreateView,
    PatientNoteDetailView,
    DoctorReportListCreateView,
    DoctorReportDetailView,
    doctor_dashboard_api,
    doctor_schedule_view,
    available_slots_view,
    patient_history_view,
    doctor_performance_view,
    set_availability_view,
    public_doctor_list,
    # Frontend page views
    doctor_appointments_page,
    doctor_patients_page,
    doctor_schedule_page,
    doctor_records_page,
    doctor_prescriptions_page,
    doctor_lab_requests_page,
)

app_name = 'doctors'

urlpatterns = [
    # ── Doctor Portal Frontend Pages ─────────────────────────────────────────
    path('dashboard/', doctor_dashboard, name='dashboard'),
    path('appointments/', doctor_appointments_page, name='appointments'),
    path('patients/', doctor_patients_page, name='patients'),
    path('schedule/', doctor_schedule_page, name='my_schedule'),
    path('records/', doctor_records_page, name='records'),
    path('prescriptions/', doctor_prescriptions_page, name='prescriptions'),
    path('lab-requests/', doctor_lab_requests_page, name='lab_requests'),
    path('reports/', DoctorReportListCreateView.as_view(), name='reports'),
    path('performance/', doctor_performance_view, name='performance'),

    # ── Doctor Portal API Endpoints ───────────────────────────────────────────
    path('api/dashboard/', doctor_dashboard_api, name='api_dashboard'),
    path('api/schedule/', doctor_schedule_view, name='api_schedule'),
    path('api/availability/', set_availability_view, name='api_availability'),
    path('api/available-slots/', available_slots_view, name='available_slots'),
    path('api/patient-history/<str:patient_id>/', patient_history_view, name='patient_history'),

    # ── REST API Routes ───────────────────────────────────────────────────────
    path('', DoctorListCreateView.as_view(), name='doctor_list'),
    path('<int:pk>/', DoctorDetailView.as_view(), name='doctor_detail'),
    path('public/', public_doctor_list, name='public_doctor_list'),
    path('departments/', DepartmentListCreateView.as_view(), name='department_list'),
    path('departments/<int:pk>/', DepartmentDetailView.as_view(), name='department_detail'),
    path('specializations/', SpecializationListCreateView.as_view(), name='specialization_list'),
    path('specializations/<int:pk>/', SpecializationDetailView.as_view(), name='specialization_detail'),
    path('schedules/', DoctorScheduleListCreateView.as_view(), name='schedule_list'),
    path('schedules/<int:pk>/', DoctorScheduleDetailView.as_view(), name='schedule_detail'),
    path('availability-list/', DoctorAvailabilityListCreateView.as_view(), name='availability_list'),
    path('availability-list/<int:pk>/', DoctorAvailabilityDetailView.as_view(), name='availability_detail'),
    path('notes/', PatientNoteListCreateView.as_view(), name='note_list'),
    path('notes/<int:pk>/', PatientNoteDetailView.as_view(), name='note_detail'),
    path('api-reports/', DoctorReportListCreateView.as_view(), name='report_list'),
    path('api-reports/<int:pk>/', DoctorReportDetailView.as_view(), name='report_detail'),
]
