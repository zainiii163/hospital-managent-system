"""
Patient portal frontend views — dedicated pages per section.
"""
from django.shortcuts import render
from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.authentication.decorators import role_required
from apps.dashboard.models import DashboardLayout
from apps.appointments.models import Appointment
from apps.billing.models import Invoice
from apps.laboratory.models import LabRequest
from .models import Patient, MedicalRecord, MedicalReport, Prescription, PatientTimeline

User = get_user_model()


def _patient_layout(request, page_title):
    layout, _ = DashboardLayout.objects.get_or_create(
        user=request.user,
        defaults={'theme': 'light', 'sidebar_collapsed': False},
    )
    try:
        patient = Patient.objects.select_related('user').get(user=request.user)
    except Patient.DoesNotExist:
        patient = None
    return layout, patient, {'layout': layout, 'patient': patient, 'page_title': page_title}


@role_required(User.UserRole.PATIENT)
def patient_appointments(request):
    layout, patient, ctx = _patient_layout(request, 'My Appointments')
    appointments = []
    if patient:
        appointments = Appointment.objects.filter(
            patient=patient,
        ).select_related('doctor__user', 'doctor__department').order_by('-appointment_date')
    ctx.update({'appointments': appointments})
    return render(request, 'dashboard/patient/appointments.html', ctx)


@role_required(User.UserRole.PATIENT)
def patient_medical_history(request):
    layout, patient, ctx = _patient_layout(request, 'Medical History')
    records = []
    reports = []
    timeline = []
    if patient:
        records = MedicalRecord.objects.filter(patient=patient).select_related('doctor').order_by('-visit_date')
        reports = MedicalReport.objects.filter(patient=patient).order_by('-report_date')
        timeline = PatientTimeline.objects.filter(patient=patient).order_by('-timestamp')[:30]
    ctx.update({'medical_records': records, 'medical_reports': reports, 'timeline': timeline})
    return render(request, 'dashboard/patient/medical_history.html', ctx)


@role_required(User.UserRole.PATIENT)
def patient_billing(request):
    layout, patient, ctx = _patient_layout(request, 'Billing & Payments')
    invoices = []
    if patient:
        invoices = Invoice.objects.filter(patient=patient).order_by('-invoice_date')
    ctx.update({'invoices': invoices})
    return render(request, 'dashboard/patient/billing.html', ctx)


@role_required(User.UserRole.PATIENT)
def patient_profile(request):
    layout, patient, ctx = _patient_layout(request, 'My Profile')
    if request.method == 'POST' and patient:
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name).strip()
        user.last_name = request.POST.get('last_name', user.last_name).strip()
        user.phone_number = request.POST.get('phone_number', user.phone_number).strip()
        user.save(update_fields=['first_name', 'last_name', 'phone_number'])
        patient.phone_number = request.POST.get('phone_number', patient.phone_number).strip()
        patient.address = request.POST.get('address', patient.address).strip()
        patient.emergency_contact_name = request.POST.get(
            'emergency_contact_name', patient.emergency_contact_name
        ).strip()
        patient.emergency_contact_phone = request.POST.get(
            'emergency_contact_phone', patient.emergency_contact_phone
        ).strip()
        patient.save()
        ctx['saved'] = True
    ctx.update({'profile': getattr(request.user, 'profile', None)})
    return render(request, 'dashboard/patient/profile.html', ctx)


@role_required(User.UserRole.PATIENT)
def patient_lab_results(request):
    layout, patient, ctx = _patient_layout(request, 'Lab Results')
    lab_requests = []
    if patient:
        lab_requests = LabRequest.objects.filter(
            patient=patient,
            status='completed',
        ).select_related('doctor__user').prefetch_related('items__lab_test', 'items__result').order_by('-completed_at')
    ctx.update({'lab_requests': lab_requests})
    return render(request, 'dashboard/patient/lab_results.html', ctx)


@role_required(User.UserRole.PATIENT)
def patient_prescriptions(request):
    layout, patient, ctx = _patient_layout(request, 'Prescriptions')
    active_rx = []
    past_rx = []
    if patient:
        all_rx = Prescription.objects.filter(patient=patient).select_related('doctor').order_by('-start_date')
        active_rx = all_rx.filter(is_active=True)
        past_rx = all_rx.filter(is_active=False)
    ctx.update({'active_prescriptions': active_rx, 'past_prescriptions': past_rx})
    return render(request, 'dashboard/patient/prescriptions.html', ctx)
