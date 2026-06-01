from rest_framework import serializers
from django.utils import timezone
from .models import (
    Appointment,
    AppointmentFeedback,
    TimeSlot,
    Queue,
    AppointmentReminder
)


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    patient_id_number = serializers.SerializerMethodField()
    doctor_id_number = serializers.SerializerMethodField()
    
    class Meta:
        model = Appointment
        fields = [
            'id', 'appointment_id', 'patient', 'patient_name', 'patient_id_number',
            'doctor', 'doctor_name', 'doctor_id_number', 'appointment_date',
            'appointment_type', 'status', 'reason', 'symptoms', 'notes',
            'is_paid', 'cancellation_reason', 'cancelled_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()
    
    def get_patient_id_number(self, obj):
        return obj.patient.patient_id
    
    def get_doctor_id_number(self, obj):
        return obj.doctor.doctor_id


class AppointmentFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentFeedback
        fields = [
            'id', 'appointment', 'rating', 'comments',
            'would_recommend', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class TimeSlotSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    doctor_id = serializers.SerializerMethodField()
    is_available = serializers.ReadOnlyField()
    is_past = serializers.ReadOnlyField()
    appointment_details = serializers.SerializerMethodField()

    class Meta:
        model = TimeSlot
        fields = [
            'id', 'slot_id', 'doctor', 'doctor_name', 'doctor_id',
            'date', 'start_time', 'end_time', 'duration_minutes',
            'status', 'appointment', 'appointment_details',
            'is_emergency_slot', 'priority_level',
            'is_available', 'is_past',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'slot_id', 'created_at', 'updated_at']

    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()

    def get_doctor_id(self, obj):
        return obj.doctor.doctor_id

    def get_appointment_details(self, obj):
        if obj.appointment:
            return AppointmentSerializer(obj.appointment).data
        return None


class TimeSlotCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating time slots with automatic slot_id generation."""
    class Meta:
        model = TimeSlot
        fields = [
            'doctor', 'date', 'start_time', 'end_time',
            'duration_minutes', 'status', 'is_emergency_slot', 'priority_level'
        ]

    def create(self, validated_data):
        import secrets
        validated_data['slot_id'] = f"TS{secrets.token_hex(8).upper()}"
        return super().create(validated_data)


class QueueSerializer(serializers.ModelSerializer):
    appointment_id = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    wait_duration = serializers.ReadOnlyField()
    consultation_duration = serializers.ReadOnlyField()

    class Meta:
        model = Queue
        fields = [
            'id', 'queue_id', 'appointment', 'appointment_id',
            'patient_name', 'doctor_name', 'queue_number',
            'priority', 'status', 'estimated_wait_time',
            'actual_wait_time', 'called_at', 'consultation_started_at',
            'consultation_ended_at', 'wait_duration', 'consultation_duration',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'queue_id', 'created_at', 'updated_at']

    def get_appointment_id(self, obj):
        return obj.appointment.appointment_id

    def get_patient_name(self, obj):
        return obj.appointment.patient.user.get_full_name()

    def get_doctor_name(self, obj):
        return obj.appointment.doctor.user.get_full_name()


class QueueCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating queue entries with automatic queue_id generation."""
    class Meta:
        model = Queue
        fields = [
            'appointment', 'queue_number', 'priority',
            'estimated_wait_time', 'notes'
        ]

    def create(self, validated_data):
        import secrets
        validated_data['queue_id'] = f"Q{secrets.token_hex(8).upper()}"
        return super().create(validated_data)


class AppointmentReminderSerializer(serializers.ModelSerializer):
    appointment_id = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()

    class Meta:
        model = AppointmentReminder
        fields = [
            'id', 'reminder_id', 'appointment', 'appointment_id',
            'patient_name', 'reminder_type', 'scheduled_at',
            'sent_at', 'status', 'recipient', 'message',
            'error_message', 'retry_count', 'created_at'
        ]
        read_only_fields = ['id', 'reminder_id', 'created_at']

    def get_appointment_id(self, obj):
        return obj.appointment.appointment_id

    def get_patient_name(self, obj):
        return obj.appointment.patient.user.get_full_name()


class AppointmentReminderCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating reminders with automatic reminder_id generation."""
    class Meta:
        model = AppointmentReminder
        fields = [
            'appointment', 'reminder_type', 'scheduled_at',
            'recipient', 'message'
        ]

    def create(self, validated_data):
        import secrets
        validated_data['reminder_id'] = f"RM{secrets.token_hex(8).upper()}"
        return super().create(validated_data)


class AppointmentDetailSerializer(serializers.ModelSerializer):
    """Detailed appointment serializer with all related data."""
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    patient_id_number = serializers.SerializerMethodField()
    doctor_id_number = serializers.SerializerMethodField()
    time_slot = TimeSlotSerializer(read_only=True)
    queue = QueueSerializer(read_only=True)
    feedback = AppointmentFeedbackSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'appointment_id', 'patient', 'patient_name', 'patient_id_number',
            'doctor', 'doctor_name', 'doctor_id_number', 'appointment_date',
            'appointment_type', 'status', 'reason', 'symptoms', 'notes',
            'is_paid', 'cancellation_reason', 'cancelled_at',
            'time_slot', 'queue', 'feedback',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()

    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()

    def get_patient_id_number(self, obj):
        return obj.patient.patient_id

    def get_doctor_id_number(self, obj):
        return obj.doctor.doctor_id
