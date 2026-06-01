from rest_framework import generics, status, viewsets, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, action
from django_filters.rest_framework import DjangoFilterBackend
from core.pagination.custom import StandardResultsSetPagination
from apps.authentication.permissions import (
    IsAdminOrDoctorOrReceptionistOrPatient,
    IsAdminOrDoctorOrReceptionistOrPatientOrPharmacist,
    IsAdminOrDoctorOrReceptionist,
    IsAdminOrReceptionist,
    IsMedicalRecordOwnerOrAssigned,
    ReadOnlyForPatient,
    ReadOnlyForPharmacist,
)
from apps.authentication.queryset_filters import (
    filter_patients_queryset,
    filter_medical_records_queryset,
    filter_patient_related_queryset,
)
from .models import (
    Patient, MedicalRecord, VitalSigns, Allergy, EmergencyContact,
    MedicalReport, Prescription, PatientTimeline
)
from .serializers import (
    PatientSerializer, PatientDetailSerializer,
    MedicalRecordSerializer, VitalSignsSerializer,
    AllergySerializer, EmergencyContactSerializer,
    MedicalReportSerializer, PrescriptionSerializer,
    PatientTimelineSerializer
)
from .services import (
    PatientService, MedicalRecordService, VitalSignsService,
    AllergyService, EmergencyContactService, MedicalReportService,
    PrescriptionService, PatientTimelineService
)


class PatientViewSet(viewsets.ModelViewSet):
    """ViewSet for Patient model with pagination and filtering."""
    permission_classes = [
        IsAuthenticated,
        IsAdminOrDoctorOrReceptionistOrPatientOrPharmacist,
        ReadOnlyForPatient,
        ReadOnlyForPharmacist,
    ]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['gender', 'blood_group', 'is_active']
    search_fields = ['user__first_name', 'user__last_name', 'patient_id', 'phone_number']
    ordering_fields = ['created_at', 'date_of_birth', 'patient_id']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return filter_patients_queryset(
            self.request.user,
            Patient.objects.select_related('user').all(),
        )
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return PatientDetailSerializer
        return PatientSerializer
    
    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated, IsAdminOrReceptionist])
    def register(self, request):
        """Register a new patient with user account."""
        from django.contrib.auth import get_user_model
        from apps.authentication.services import AuthenticationService
        import secrets
        
        User = get_user_model()
        
        try:
            # Create user account
            username = request.data.get('username') or request.data.get('email')
            user_data = {
                'username': username,
                'email': request.data.get('email'),
                'first_name': request.data.get('first_name'),
                'last_name': request.data.get('last_name'),
                'phone_number': request.data.get('phone_number', ''),
                'role': User.UserRole.PATIENT,
                'password': request.data.get('password', 'Patient123!')
            }
            
            user, tokens = AuthenticationService.register_user(user_data, request)
            
            # Create patient profile
            patient = Patient.objects.create(
                user=user,
                patient_id=f"PAT{secrets.token_hex(4).upper()}",
                date_of_birth=request.data.get('date_of_birth'),
                gender=request.data.get('gender'),
                blood_group=request.data.get('blood_group'),
                address=request.data.get('address'),
                phone_number=request.data.get('phone_number'),
                emergency_contact_name=request.data.get('emergency_contact_name'),
                emergency_contact_phone=request.data.get('emergency_contact_phone'),
                allergies=request.data.get('medical_history', ''),
                chronic_conditions=request.data.get('current_medications', ''),
                is_active=True
            )
            
            serializer = PatientSerializer(patient)
            return Response({
                **serializer.data,
                'username': user.username,
                'message': 'Patient registered successfully'
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get patient statistics."""
        service = PatientService()
        try:
            stats = service.get_patient_statistics(pk)
            return Response(stats)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def timeline(self, request, pk=None):
        """Get patient timeline."""
        service = PatientTimelineService()
        limit = int(request.query_params.get('limit', 50))
        try:
            timeline = service.get_patient_timeline(pk, limit)
            serializer = PatientTimelineSerializer(timeline, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate patient account."""
        service = PatientService()
        try:
            patient = service.deactivate_patient(pk)
            serializer = PatientSerializer(patient)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class MedicalRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for MedicalRecord model."""
    permission_classes = [
        IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient,
        ReadOnlyForPatient, IsMedicalRecordOwnerOrAssigned,
    ]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'doctor']
    search_fields = ['diagnosis', 'chief_complaint', 'symptoms']
    ordering_fields = ['visit_date', 'created_at']
    ordering = ['-visit_date']
    
    def get_queryset(self):
        return filter_medical_records_queryset(
            self.request.user,
            MedicalRecord.objects.select_related('patient', 'doctor').all(),
        )
    
    def get_serializer_class(self):
        return MedicalRecordSerializer
    
    def perform_create(self, serializer):
        service = MedicalRecordService()
        patient = serializer.validated_data['patient']
        doctor = self.request.user
        service.create_medical_record(patient, doctor, **serializer.validated_data)
    
    @action(detail=False, methods=['get'])
    def patient_history(self, request):
        """Get medical history for a specific patient."""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response({'error': 'patient_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        service = MedicalRecordService()
        try:
            history = service.get_patient_medical_history(patient_id)
            serializer = MedicalRecordSerializer(history, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class VitalSignsViewSet(viewsets.ModelViewSet):
    """ViewSet for VitalSigns model."""
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient, ReadOnlyForPatient]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['patient']
    ordering_fields = ['recorded_at']
    ordering = ['-recorded_at']
    
    def get_queryset(self):
        return filter_patient_related_queryset(
            self.request.user,
            VitalSigns.objects.select_related('patient').all(),
        )
    
    def get_serializer_class(self):
        return VitalSignsSerializer
    
    def perform_create(self, serializer):
        service = VitalSignsService()
        patient = serializer.validated_data['patient']
        recorded_by = self.request.user
        service.record_vital_signs(patient, recorded_by, **serializer.validated_data)
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Get latest vital signs for a patient."""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response({'error': 'patient_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        service = VitalSignsService()
        try:
            vital_signs = service.get_latest_vital_signs(patient_id)
            if vital_signs:
                serializer = VitalSignsSerializer(vital_signs)
                return Response(serializer.data)
            return Response({'message': 'No vital signs found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class AllergyViewSet(viewsets.ModelViewSet):
    """ViewSet for Allergy model."""
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient, ReadOnlyForPatient]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'severity', 'is_active']
    search_fields = ['allergen', 'reaction']
    ordering_fields = ['severity', 'allergen', 'created_at']
    ordering = ['-severity', 'allergen']
    
    def get_queryset(self):
        return filter_patient_related_queryset(
            self.request.user,
            Allergy.objects.select_related('patient').all(),
        )
    
    def get_serializer_class(self):
        return AllergySerializer
    
    def perform_create(self, serializer):
        service = AllergyService()
        patient = serializer.validated_data['patient']
        service.add_allergy(patient, **serializer.validated_data)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active allergies for a patient."""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response({'error': 'patient_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        service = AllergyService()
        try:
            allergies = service.get_active_allergies(patient_id)
            serializer = AllergySerializer(allergies, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class EmergencyContactViewSet(viewsets.ModelViewSet):
    """ViewSet for EmergencyContact model."""
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient, ReadOnlyForPatient]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'relationship', 'is_primary']
    search_fields = ['name', 'phone_number', 'email']
    ordering_fields = ['is_primary', 'name', 'created_at']
    ordering = ['-is_primary', 'name']
    
    def get_queryset(self):
        return filter_patient_related_queryset(
            self.request.user,
            EmergencyContact.objects.select_related('patient').all(),
        )
    
    def get_serializer_class(self):
        return EmergencyContactSerializer
    
    def perform_create(self, serializer):
        service = EmergencyContactService()
        patient = serializer.validated_data['patient']
        service.add_emergency_contact(patient, **serializer.validated_data)


class MedicalReportViewSet(viewsets.ModelViewSet):
    """ViewSet for MedicalReport model."""
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient, ReadOnlyForPatient]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'report_type', 'is_confidential']
    search_fields = ['title', 'description']
    ordering_fields = ['report_date', 'created_at']
    ordering = ['-report_date', '-created_at']
    
    def get_queryset(self):
        return filter_patient_related_queryset(
            self.request.user,
            MedicalReport.objects.select_related('patient', 'uploaded_by').all(),
        )
    
    def get_serializer_class(self):
        return MedicalReportSerializer
    
    def perform_create(self, serializer):
        service = MedicalReportService()
        patient = serializer.validated_data['patient']
        uploaded_by = self.request.user
        service.upload_report(patient, uploaded_by, **serializer.validated_data)
    
    @action(detail=False, methods=['get'])
    def patient_reports(self, request):
        """Get reports for a patient."""
        patient_id = request.query_params.get('patient_id')
        report_type = request.query_params.get('report_type')
        
        if not patient_id:
            return Response({'error': 'patient_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        service = MedicalReportService()
        try:
            reports = service.get_patient_reports(patient_id, report_type)
            serializer = MedicalReportSerializer(reports, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class PrescriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for Prescription model."""
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient, ReadOnlyForPatient]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'doctor', 'is_active']
    search_fields = ['medication_name', 'instructions']
    ordering_fields = ['start_date', 'created_at']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return filter_patient_related_queryset(
            self.request.user,
            Prescription.objects.select_related('patient', 'doctor').all(),
        )
    
    def get_serializer_class(self):
        return PrescriptionSerializer
    
    def perform_create(self, serializer):
        service = PrescriptionService()
        patient = serializer.validated_data['patient']
        doctor = self.request.user
        service.create_prescription(patient, doctor, **serializer.validated_data)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active prescriptions for a patient."""
        patient_id = request.query_params.get('patient_id')
        if not patient_id:
            return Response({'error': 'patient_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)
        
        service = PrescriptionService()
        try:
            prescriptions = service.get_active_prescriptions(patient_id)
            serializer = PrescriptionSerializer(prescriptions, many=True)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a prescription."""
        service = PrescriptionService()
        try:
            prescription = service.deactivate_prescription(pk)
            serializer = PrescriptionSerializer(prescription)
            return Response(serializer.data)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


class PatientTimelineViewSet(viewsets.ReadOnlyModelViewSet):
    """ReadOnly ViewSet for PatientTimeline model."""
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient]
    pagination_class = StandardResultsSetPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['patient', 'event_type']
    search_fields = ['title', 'description']
    ordering_fields = ['timestamp', 'created_at']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        return filter_patient_related_queryset(
            self.request.user,
            PatientTimeline.objects.select_related('patient', 'performed_by').all(),
        )
    
    def get_serializer_class(self):
        return PatientTimelineSerializer
    
    @action(detail=False, methods=['post'])
    def add_event(self, request):
        """Add a custom timeline event."""
        service = PatientTimelineService()
        try:
            patient_id = request.data.get('patient_id')
            patient = Patient.objects.get(id=patient_id)
            
            event = service.add_timeline_event(
                patient=patient,
                event_type=request.data.get('event_type', 'other'),
                title=request.data.get('title'),
                description=request.data.get('description'),
                performed_by=request.user,
                related_record_id=request.data.get('related_record_id'),
                related_record_type=request.data.get('related_record_type'),
                metadata=request.data.get('metadata', {})
            )
            
            serializer = PatientTimelineSerializer(event)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrDoctorOrReceptionistOrPatient])
def patient_dashboard(request, patient_id):
    """Get comprehensive patient dashboard with summary information."""
    patient_service = PatientService()
    timeline_service = PatientTimelineService()
    
    try:
        patient = filter_patients_queryset(
            request.user,
            Patient.objects.select_related('user'),
        ).get(id=patient_id)
        statistics = patient_service.get_patient_statistics(patient_id)
        timeline = timeline_service.get_patient_timeline(patient_id, limit=10)
        
        return Response({
            'patient': PatientDetailSerializer(patient).data,
            'statistics': statistics,
            'recent_timeline': PatientTimelineSerializer(timeline, many=True).data
        })
    except Patient.DoesNotExist:
        return Response(
            {'error': 'Patient not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
