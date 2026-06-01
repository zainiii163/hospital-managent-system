from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from apps.authentication.decorators import role_required
from apps.authentication.permissions import (
    IsAdmin,
    IsDoctor,
    IsAdminOrReceptionist,
    IsAdminOrDoctorOrReceptionist,
    IsAdminOrDoctorOrReceptionistOrPatient,
    IsAdminOrDoctorOrReceptionistOrPatientOrPharmacist,
    ReadOnlyForPatient,
    ReadOnlyForPharmacist,
)
from .models import Department, Specialization, Doctor, DoctorSchedule, DoctorAvailability, PatientNote, DoctorReport
from .serializers import (
    DepartmentSerializer,
    SpecializationSerializer,
    DoctorSerializer,
    DoctorDetailSerializer,
    DoctorScheduleSerializer,
    DoctorAvailabilitySerializer,
    PatientNoteSerializer,
    DoctorReportSerializer
)
from .services import DoctorService


class DepartmentListCreateView(generics.ListCreateAPIView):
    """List and create departments."""
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code']


class DepartmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a department."""
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]


class SpecializationListCreateView(generics.ListCreateAPIView):
    """List and create specializations."""
    queryset = Specialization.objects.all()
    serializer_class = SpecializationSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['is_active']
    search_fields = ['name', 'code']


class SpecializationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a specialization."""
    queryset = Specialization.objects.all()
    serializer_class = SpecializationSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]


class DoctorListCreateView(generics.ListCreateAPIView):
    """List and create doctors."""
    queryset = Doctor.objects.select_related('user', 'department').prefetch_related('specializations').all()
    serializer_class = DoctorSerializer
    permission_classes = [
        IsAuthenticated,
        IsAdminOrDoctorOrReceptionistOrPatientOrPharmacist,
        ReadOnlyForPatient,
        ReadOnlyForPharmacist,
    ]
    filterset_fields = ['department', 'specializations', 'status', 'is_active']
    search_fields = [
        'user__first_name',
        'user__last_name',
        'doctor_id',
        'license_number'
    ]
    ordering_fields = ['rating', 'experience_years', 'consultation_fee']


class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a doctor."""
    queryset = Doctor.objects.select_related('user', 'department').prefetch_related('specializations').all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]


class DoctorScheduleListCreateView(generics.ListCreateAPIView):
    """List and create doctor schedules."""
    serializer_class = DoctorScheduleSerializer
    permission_classes = [IsAuthenticated, IsDoctor]
    filterset_fields = ['doctor', 'day_of_week', 'is_available']

    def get_queryset(self):
        queryset = DoctorSchedule.objects.select_related('doctor').all()
        doctor_id = self.request.query_params.get('doctor_id', None)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        return queryset


class DoctorScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a doctor schedule."""
    queryset = DoctorSchedule.objects.select_related('doctor').all()
    serializer_class = DoctorScheduleSerializer
    permission_classes = [IsAuthenticated, IsDoctor]


class DoctorAvailabilityListCreateView(generics.ListCreateAPIView):
    """List and create doctor availability exceptions."""
    serializer_class = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated, IsDoctor]
    filterset_fields = ['doctor', 'status', 'date']

    def get_queryset(self):
        queryset = DoctorAvailability.objects.select_related('doctor').all()
        doctor_id = self.request.query_params.get('doctor_id', None)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        return queryset


class DoctorAvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete doctor availability."""
    queryset = DoctorAvailability.objects.select_related('doctor').all()
    serializer_class = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated, IsDoctor]


class PatientNoteListCreateView(generics.ListCreateAPIView):
    """List and create patient notes."""
    serializer_class = PatientNoteSerializer
    permission_classes = [IsAuthenticated, IsDoctor]
    filterset_fields = ['doctor', 'patient', 'note_type', 'is_alert']

    def get_queryset(self):
        queryset = PatientNote.objects.select_related('doctor', 'patient').all()
        doctor_id = self.request.query_params.get('doctor_id', None)
        patient_id = self.request.query_params.get('patient_id', None)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        return queryset


class PatientNoteDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a patient note."""
    queryset = PatientNote.objects.select_related('doctor', 'patient').all()
    serializer_class = PatientNoteSerializer
    permission_classes = [IsAuthenticated, IsDoctor]


class DoctorReportListCreateView(generics.ListCreateAPIView):
    """List and create doctor reports."""
    serializer_class = DoctorReportSerializer
    permission_classes = [IsAuthenticated, IsDoctor]
    filterset_fields = ['doctor', 'patient', 'report_type', 'is_confidential']

    def get_queryset(self):
        queryset = DoctorReport.objects.select_related('doctor', 'patient').all()
        doctor_id = self.request.query_params.get('doctor_id', None)
        patient_id = self.request.query_params.get('patient_id', None)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        return queryset


class DoctorReportDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a doctor report."""
    queryset = DoctorReport.objects.select_related('doctor', 'patient').all()
    serializer_class = DoctorReportSerializer
    permission_classes = [IsAuthenticated, IsDoctor]


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDoctor])
def doctor_dashboard_api(request):
    """Get doctor dashboard data."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    if not doctor:
        return Response(
            {'error': 'Doctor profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    data = DoctorService.get_doctor_dashboard_data(doctor)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDoctor])
def doctor_schedule_view(request):
    """Get doctor schedule with availability (API)."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    if not doctor:
        return Response(
            {'error': 'Doctor profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')

    raw = DoctorService.get_doctor_schedule(doctor, start_date, end_date)

    # Serialize QuerySets so DRF can convert them to JSON
    serialized = {
        'weekly_schedule': DoctorScheduleSerializer(raw['weekly_schedule'], many=True).data,
        'availability_exceptions': DoctorAvailabilitySerializer(
            raw['availability_exceptions'], many=True
        ).data,
    }
    return Response(serialized)


# ── Frontend (HTML) views for the Doctor Portal ──────────────────────────────

@role_required('doctor')
def doctor_appointments_page(request):
    """Doctor appointments page – shows all appointments for the logged-in doctor."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    today = timezone.now().date()

    upcoming = []
    past = []
    if doctor:
        from apps.appointments.models import Appointment
        upcoming = (
            Appointment.objects
            .filter(doctor=doctor, appointment_date__date__gte=today)
            .select_related('patient__user')
            .order_by('appointment_date')
        )
        past = (
            Appointment.objects
            .filter(doctor=doctor, appointment_date__date__lt=today)
            .select_related('patient__user')
            .order_by('-appointment_date')[:20]
        )

    context = {
        'doctor': doctor,
        'upcoming_appointments': upcoming,
        'past_appointments': past,
        'page_title': 'My Appointments',
        'today': today,
    }
    return render(request, 'doctors/appointments.html', context)


@role_required('doctor')
def doctor_patients_page(request):
    """Doctor patients page – lists patients seen by this doctor."""
    from apps.appointments.models import Appointment
    from apps.patients.models import Patient

    doctor = DoctorService.get_doctor_by_user(request.user)
    patients = []
    if doctor:
        patient_ids = (
            Appointment.objects
            .filter(doctor=doctor)
            .values_list('patient_id', flat=True)
            .distinct()
        )
        patients = (
            Patient.objects
            .filter(id__in=patient_ids, is_active=True)
            .select_related('user')
            .order_by('user__first_name')
        )

    context = {
        'doctor': doctor,
        'patients': patients,
        'patient_count': len(list(patients)),
        'page_title': 'My Patients',
    }
    return render(request, 'doctors/patients.html', context)


@role_required('doctor')
def doctor_schedule_page(request):
    """Doctor schedule page – shows weekly schedule and availability exceptions."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    weekly_schedule = []
    availability_exceptions = []
    if doctor:
        weekly_schedule = DoctorSchedule.objects.filter(doctor=doctor).order_by('day_of_week')
        availability_exceptions = (
            DoctorAvailability.objects
            .filter(doctor=doctor)
            .order_by('date')
        )

    context = {
        'doctor': doctor,
        'weekly_schedule': weekly_schedule,
        'availability_exceptions': availability_exceptions,
        'page_title': 'My Schedule',
    }
    return render(request, 'doctors/schedule.html', context)


@role_required('doctor')
def doctor_records_page(request):
    """Doctor medical records page."""
    from apps.patients.models import MedicalRecord

    doctor = DoctorService.get_doctor_by_user(request.user)
    records = []
    if doctor:
        records = (
            MedicalRecord.objects
            .filter(doctor=doctor.user)
            .select_related('patient__user')
            .order_by('-visit_date')
        )

    context = {
        'doctor': doctor,
        'records': records,
        'page_title': 'Medical Records',
    }
    return render(request, 'doctors/records.html', context)


@role_required('doctor')
def doctor_prescriptions_page(request):
    """Doctor prescriptions page."""
    from apps.patients.models import Prescription

    doctor = DoctorService.get_doctor_by_user(request.user)
    prescriptions = []
    if doctor:
        prescriptions = (
            Prescription.objects
            .filter(doctor=doctor.user)
            .select_related('patient__user')
            .order_by('-created_at')
        )

    context = {
        'doctor': doctor,
        'prescriptions': prescriptions,
        'page_title': 'Prescriptions',
    }
    return render(request, 'doctors/prescriptions.html', context)


@role_required('doctor')
def doctor_lab_requests_page(request):
    """Doctor lab requests page."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    lab_requests = []
    try:
        from apps.laboratory.models import LabRequest
        if doctor:
            lab_requests = (
                LabRequest.objects
                .filter(doctor=doctor)
                .select_related('patient__user')
                .order_by('-requested_at')
            )
    except ImportError:
        pass

    context = {
        'doctor': doctor,
        'lab_requests': lab_requests,
        'page_title': 'Lab Requests',
    }
    return render(request, 'doctors/lab_requests.html', context)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDoctor])
def available_slots_view(request):
    """Get available appointment slots for a doctor."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    if not doctor:
        return Response(
            {'error': 'Doctor profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    date_str = request.query_params.get('date')
    if not date_str:
        return Response(
            {'error': 'Date parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from datetime import datetime
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    slots = DoctorService.get_available_slots(doctor, date)
    return Response({'date': date_str, 'slots': slots})


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDoctor])
def patient_history_view(request, patient_id):
    """Get patient history for a doctor."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    if not doctor:
        return Response(
            {'error': 'Doctor profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    from apps.patients.models import Patient
    try:
        patient = Patient.objects.get(patient_id=patient_id)
    except Patient.DoesNotExist:
        return Response(
            {'error': 'Patient not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    history = DoctorService.get_patient_history(doctor, patient)
    return Response(history)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsDoctor])
def doctor_performance_view(request):
    """Get doctor performance metrics."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    if not doctor:
        return Response(
            {'error': 'Doctor profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    days = int(request.query_params.get('days', 30))
    metrics = DoctorService.get_doctor_performance_metrics(doctor, days)
    return Response(metrics)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsDoctor])
def set_availability_view(request):
    """Set doctor availability for a specific date."""
    doctor = DoctorService.get_doctor_by_user(request.user)
    if not doctor:
        return Response(
            {'error': 'Doctor profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    date_str = request.data.get('date')
    availability_status = request.data.get('status')
    start_time = request.data.get('start_time')
    end_time = request.data.get('end_time')
    reason = request.data.get('reason', '')
    
    if not date_str or not availability_status:
        return Response(
            {'error': 'Date and status are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        from datetime import datetime
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    availability = DoctorService.set_doctor_availability(
        doctor, date, availability_status, start_time, end_time, reason
    )
    
    serializer = DoctorAvailabilitySerializer(availability)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_doctor_list(request):
    """Public endpoint to list active doctors for appointment booking."""
    doctors = Doctor.objects.filter(
        is_active=True,
        status='active'
    ).select_related('user', 'department').prefetch_related('specializations').all()
    
    serializer = DoctorSerializer(doctors, many=True)
    return Response(serializer.data)
