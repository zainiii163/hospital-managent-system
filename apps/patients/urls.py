from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.dashboard.views import patient_dashboard
from .views_frontend import (
    patient_appointments,
    patient_medical_history,
    patient_billing,
    patient_profile,
    patient_lab_results,
    patient_prescriptions,
)
from .views import (
    PatientViewSet,
    MedicalRecordViewSet,
    VitalSignsViewSet,
    AllergyViewSet,
    EmergencyContactViewSet,
    MedicalReportViewSet,
    PrescriptionViewSet,
    PatientTimelineViewSet,
)

app_name = 'patients'

router = DefaultRouter()
router.register(r'', PatientViewSet, basename='patient')
router.register(r'medical-records', MedicalRecordViewSet, basename='medicalrecord')
router.register(r'vital-signs', VitalSignsViewSet, basename='vitalsigns')
router.register(r'allergies', AllergyViewSet, basename='allergy')
router.register(r'emergency-contacts', EmergencyContactViewSet, basename='emergencycontact')
router.register(r'medical-reports', MedicalReportViewSet, basename='medicalreport')
router.register(r'prescriptions', PrescriptionViewSet, basename='prescription')
router.register(r'timeline', PatientTimelineViewSet, basename='patienttimeline')

urlpatterns = [
    # Patient Portal Routes
    path('dashboard/', patient_dashboard, name='dashboard'),
    path('appointments/', patient_appointments, name='appointments'),
    path('reports/', patient_medical_history, name='reports'),
    path('billing/', patient_billing, name='billing'),
    path('profile/', patient_profile, name='profile'),
    path('lab-results/', patient_lab_results, name='lab_results'),
    path('prescriptions/', patient_prescriptions, name='prescriptions'),
    
    # API Routes
    path('', include(router.urls)),
]
