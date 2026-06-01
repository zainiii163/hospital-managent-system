from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, action
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.core.exceptions import ValidationError
from apps.authentication.permissions import (
    IsAdminOrDoctorOrReceptionist,
    IsAdminOrDoctorOrPatient,
    IsAdminOrReceptionist,
    ReadOnlyForPatient,
    CanManageAppointments,
)
from apps.patients.models import Patient
from apps.doctors.models import Doctor

User = get_user_model()
from apps.authentication.queryset_filters import filter_appointments_queryset
from .models import Appointment, AppointmentFeedback, TimeSlot, Queue, AppointmentReminder
from .serializers import (
    AppointmentSerializer,
    AppointmentDetailSerializer,
    AppointmentFeedbackSerializer,
    TimeSlotSerializer,
    TimeSlotCreateSerializer,
    QueueSerializer,
    QueueCreateSerializer,
    AppointmentReminderSerializer,
    AppointmentReminderCreateSerializer
)
from .services import AppointmentService, QueueService, ReminderService
from .ai_scheduling import AISchedulingService


class AppointmentListCreateView(generics.ListCreateAPIView):
    """List and create appointments."""
    queryset = Appointment.objects.select_related('patient', 'doctor').all()
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated, CanManageAppointments]
    filterset_fields = ['status', 'appointment_type', 'is_paid']
    search_fields = ['appointment_id', 'reason', 'symptoms']
    ordering_fields = ['appointment_date', 'created_at']

    def create(self, request, *args, **kwargs):
        user = request.user
        data = request.data

        if user.role == User.UserRole.PATIENT:
            try:
                patient = user.patient
            except Patient.DoesNotExist:
                return Response(
                    {'error': 'Patient profile not found. Please complete your registration.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        elif user.role in (User.UserRole.ADMIN, User.UserRole.RECEPTIONIST):
            patient_id = data.get('patient')
            if not patient_id:
                return Response({'error': 'Patient is required.'}, status=status.HTTP_400_BAD_REQUEST)
            try:
                patient = Patient.objects.get(pk=patient_id)
            except Patient.DoesNotExist:
                return Response({'error': 'Patient not found.'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response(
                {'error': 'You do not have permission to book appointments.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        doctor_id = data.get('doctor')
        if not doctor_id:
            return Response({'error': 'Please select a doctor.'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            doctor = Doctor.objects.get(pk=doctor_id, is_active=True)
        except Doctor.DoesNotExist:
            return Response({'error': 'Doctor not found.'}, status=status.HTTP_400_BAD_REQUEST)

        appointment_date = parse_datetime(data.get('appointment_date', ''))
        if not appointment_date:
            return Response({'error': 'Invalid appointment date.'}, status=status.HTTP_400_BAD_REQUEST)
        if timezone.is_naive(appointment_date):
            appointment_date = timezone.make_aware(appointment_date)

        appointment_type = data.get('appointment_type', 'consultation')
        valid_types = {choice[0] for choice in Appointment.TYPE_CHOICES}
        if appointment_type not in valid_types:
            return Response({'error': 'Invalid appointment type.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            appointment = AppointmentService.create_appointment(
                patient=patient,
                doctor=doctor,
                appointment_date=appointment_date,
                appointment_type=appointment_type,
                reason=data.get('reason', ''),
                symptoms=data.get('symptoms', ''),
                notes=data.get('notes', ''),
                is_emergency=appointment_type == 'emergency',
            )
        except ValidationError as exc:
            message = exc.messages[0] if getattr(exc, 'messages', None) else str(exc)
            return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)

        serializer = self.get_serializer(appointment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def get_queryset(self):
        queryset = filter_appointments_queryset(self.request.user, super().get_queryset())
        patient_id = self.request.query_params.get('patient_id', None)
        doctor_id = self.request.query_params.get('doctor_id', None)
        date_from = self.request.query_params.get('date_from', None)
        date_to = self.request.query_params.get('date_to', None)
        
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        if date_from:
            queryset = queryset.filter(appointment_date__gte=date_from)
        if date_to:
            queryset = queryset.filter(appointment_date__lte=date_to)
        
        return queryset


class AppointmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an appointment."""
    queryset = Appointment.objects.select_related('patient', 'doctor').all()
    serializer_class = AppointmentDetailSerializer
    permission_classes = [IsAuthenticated, CanManageAppointments, ReadOnlyForPatient]

    def get_queryset(self):
        return filter_appointments_queryset(self.request.user, super().get_queryset())


class AppointmentFeedbackCreateView(generics.CreateAPIView):
    """Create appointment feedback."""
    serializer_class = AppointmentFeedbackSerializer
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrPatient]


@api_view(['POST'])
@permission_classes([IsAuthenticated, CanManageAppointments])
def cancel_appointment(request, appointment_id):
    """Cancel an appointment."""
    queryset = filter_appointments_queryset(request.user, Appointment.objects.all())
    try:
        appointment = queryset.get(appointment_id=appointment_id)
        appointment.status = 'cancelled'
        appointment.cancellation_reason = request.data.get('reason', '')
        appointment.cancelled_at = timezone.now()
        appointment.save()
        
        return Response({
            'message': 'Appointment cancelled successfully',
            'appointment': AppointmentSerializer(appointment).data
        })
    except Appointment.DoesNotExist:
        return Response(
            {'error': 'Appointment not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, CanManageAppointments])
def reschedule_appointment(request, appointment_id):
    """Reschedule an appointment with smart validation."""
    queryset = filter_appointments_queryset(request.user, Appointment.objects.all())
    try:
        appointment = queryset.get(appointment_id=appointment_id)
        new_date_str = request.data.get('appointment_date')
        
        if not new_date_str:
            return Response(
                {'error': 'New appointment date is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from datetime import datetime
        new_date = datetime.fromisoformat(new_date_str.replace('Z', '+00:00'))
        
        rescheduled = AppointmentService.reschedule_appointment(appointment, new_date)
        
        return Response({
            'message': 'Appointment rescheduled successfully',
            'appointment': AppointmentDetailSerializer(rescheduled).data
        })
    except Appointment.DoesNotExist:
        return Response(
            {'error': 'Appointment not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except ValidationError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


class TimeSlotViewSet(viewsets.ModelViewSet):
    """ViewSet for time slot management."""
    queryset = TimeSlot.objects.select_related('doctor', 'appointment').all()
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionist]
    filterset_fields = ['doctor', 'date', 'status', 'is_emergency_slot']
    search_fields = ['slot_id']
    ordering_fields = ['date', 'start_time']

    def get_serializer_class(self):
        if self.action == 'create':
            return TimeSlotCreateSerializer
        return TimeSlotSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor_id = self.request.query_params.get('doctor_id')
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        status_filter = self.request.query_params.get('status')
        
        if doctor_id:
            queryset = queryset.filter(doctor_id=doctor_id)
        if date_from:
            queryset = queryset.filter(date__gte=date_from)
        if date_to:
            queryset = queryset.filter(date__lte=date_to)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset

    @action(detail=False, methods=['get'])
    def available(self, request):
        """Get available time slots for a doctor on a specific date."""
        doctor_id = request.query_params.get('doctor_id')
        date_str = request.query_params.get('date')
        
        if not doctor_id or not date_str:
            return Response(
                {'error': 'doctor_id and date are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from datetime import datetime
        from apps.doctors.models import Doctor
        
        try:
            doctor = Doctor.objects.get(doctor_id=doctor_id)
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
            duration = int(request.query_params.get('duration_minutes', 30))
            
            slots = AppointmentService.get_available_slots(doctor, date, duration)
            
            return Response({
                'doctor': doctor_id,
                'date': date_str,
                'duration_minutes': duration,
                'available_slots': slots
            })
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )


class QueueViewSet(viewsets.ModelViewSet):
    """ViewSet for queue management."""
    queryset = Queue.objects.select_related('appointment__patient', 'appointment__doctor').all()
    permission_classes = [IsAuthenticated, IsAdminOrDoctorOrReceptionist]
    filterset_fields = ['priority', 'status']
    search_fields = ['queue_id']
    ordering_fields = ['queue_number', 'created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return QueueCreateSerializer
        return QueueSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        doctor_id = self.request.query_params.get('doctor_id')
        date_str = self.request.query_params.get('date')
        
        if doctor_id:
            queryset = queryset.filter(appointment__doctor_id=doctor_id)
        if date_str:
            from datetime import datetime
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
                queryset = queryset.filter(created_at__date=date)
            except ValueError:
                pass
        
        return queryset

    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get active queue for a doctor."""
        doctor_id = request.query_params.get('doctor_id')
        
        if not doctor_id:
            return Response(
                {'error': 'doctor_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from apps.doctors.models import Doctor
        
        try:
            doctor = Doctor.objects.get(doctor_id=doctor_id)
            active_queue = QueueService.get_active_queue(doctor)
            
            return Response({
                'doctor': doctor_id,
                'active_queue': QueueSerializer(active_queue, many=True).data
            })
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['post'])
    def predict_wait_time(self, request):
        """Predict wait time for a new patient."""
        doctor_id = request.data.get('doctor_id')
        priority = request.data.get('priority', 'normal')
        
        if not doctor_id:
            return Response(
                {'error': 'doctor_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from apps.doctors.models import Doctor
        
        try:
            doctor = Doctor.objects.get(doctor_id=doctor_id)
            prediction = QueueService.predict_queue_wait_time(doctor, priority)
            
            return Response(prediction)
        except Doctor.DoesNotExist:
            return Response(
                {'error': 'Doctor not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'])
    def call_patient(self, request, pk=None):
        """Call the next patient in queue (for doctors)."""
        queue = self.get_object()
        doctor = queue.appointment.doctor
        
        try:
            called_queue = QueueService.call_next_patient(doctor)
            return Response({
                'message': 'Patient called successfully',
                'queue': QueueSerializer(called_queue).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'])
    def start_consultation(self, request, pk=None):
        """Start consultation for a queue entry."""
        queue = self.get_object()
        
        try:
            started_queue = QueueService.start_consultation(queue)
            return Response({
                'message': 'Consultation started successfully',
                'queue': QueueSerializer(started_queue).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['post'])
    def complete_consultation(self, request, pk=None):
        """Complete consultation for a queue entry."""
        queue = self.get_object()
        notes = request.data.get('notes', '')
        
        try:
            completed_queue = QueueService.complete_consultation(queue, notes)
            return Response({
                'message': 'Consultation completed successfully',
                'queue': QueueSerializer(completed_queue).data
            })
        except ValidationError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class AppointmentReminderViewSet(viewsets.ModelViewSet):
    """ViewSet for appointment reminder management."""
    queryset = AppointmentReminder.objects.select_related('appointment').all()
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['reminder_type', 'status']
    search_fields = ['reminder_id', 'recipient']
    ordering_fields = ['scheduled_at', 'created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return AppointmentReminderCreateSerializer
        return AppointmentReminderSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        appointment_id = self.request.query_params.get('appointment_id')
        
        if appointment_id:
            queryset = queryset.filter(appointment__appointment_id=appointment_id)
        
        return queryset

    @action(detail=False, methods=['post'])
    def send_pending(self, request):
        """Send all pending reminders that are due."""
        result = ReminderService.send_pending_reminders()
        return Response({
            'message': 'Processed pending reminders',
            'result': result
        })

    @action(detail=True, methods=['post'])
    def send(self, request, pk=None):
        """Send a specific reminder."""
        reminder = self.get_object()
        success, message = ReminderService.send_reminder(reminder)
        
        if success:
            return Response({
                'message': message,
                'reminder': AppointmentReminderSerializer(reminder).data
            })
        else:
            return Response(
                {'error': message},
                status=status.HTTP_400_BAD_REQUEST
            )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrDoctorOrPatient])
def ai_schedule_appointment(request):
    """
    AI-powered scheduling: ranks real available slots using OpenAI.
    Requires symptoms and reason; optionally patient_id for real patient context.
    """
    symptoms = request.data.get('symptoms', '')
    reason = request.data.get('reason', '')
    patient_id = request.data.get('patient_id')
    doctor_id = request.data.get('doctor_id')
    preferred_date = request.data.get('preferred_date')
    urgency = request.data.get('urgency', 'normal')

    if not symptoms or not reason:
        return Response(
            {'error': 'symptoms and reason are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        service = AISchedulingService()
        result = service.recommend_slots(
            symptoms=symptoms,
            reason=reason,
            patient_id=patient_id,
            doctor_id=doctor_id,
            preferred_date=preferred_date,
            urgency=urgency,
        )

        if result.get('success'):
            from apps.ai_services.models import AIServiceLog
            from apps.ai_services.services.patient_context import get_patient_by_id
            patient = get_patient_by_id(patient_id) if patient_id else None
            AIServiceLog.objects.create(
                service_type='appointment_optimization',
                user=request.user,
                patient=patient,
                request_data={
                    'symptoms': symptoms,
                    'reason': reason,
                    'patient_id': patient_id,
                    'doctor_id': doctor_id,
                },
                response_data=result.get('data', {}),
                status='completed',
                model_used=result.get('model_used', ''),
            )
            return Response(result)
        return Response(result, status=status.HTTP_400_BAD_REQUEST)
    except ValueError as e:
        return Response(
            {'error': str(e), 'hint': 'Ensure OPENAI_API_KEY is set in .env'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
