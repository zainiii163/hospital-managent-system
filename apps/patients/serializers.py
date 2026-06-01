from rest_framework import serializers
from django.core.validators import FileExtensionValidator
from django.utils import timezone
from .models import (
    Patient, MedicalRecord, VitalSigns, Allergy, EmergencyContact,
    MedicalReport, Prescription, PatientTimeline
)


class PatientSerializer(serializers.ModelSerializer):
    user_details = serializers.SerializerMethodField()
    age = serializers.ReadOnlyField()
    full_name = serializers.ReadOnlyField(source='user.get_full_name')
    
    class Meta:
        model = Patient
        fields = [
            'id', 'user', 'user_details', 'patient_id', 'date_of_birth',
            'gender', 'blood_group', 'address', 'phone_number',
            'emergency_contact_name', 'emergency_contact_phone',
            'insurance_provider', 'insurance_number', 'allergies_text',
            'chronic_conditions', 'is_active', 'created_at', 'updated_at',
            'age', 'full_name'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'age', 'full_name']
    
    def get_user_details(self, obj):
        return {
            'email': obj.user.email,
            'first_name': obj.user.first_name,
            'last_name': obj.user.last_name,
            'phone_number': obj.user.phone_number,
        }
    
    def validate_date_of_birth(self, value):
        """Validate date of birth is not in the future."""
        if value > timezone.now().date():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value
    
    def validate_phone_number(self, value):
        """Validate phone number format."""
        if not value.isdigit() or len(value) < 10:
            raise serializers.ValidationError("Phone number must be at least 10 digits.")
        return value


class MedicalRecordSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalRecord
        fields = [
            'id', 'patient', 'patient_name', 'doctor', 'doctor_name',
            'visit_date', 'chief_complaint', 'diagnosis', 'symptoms',
            'treatment', 'prescription', 'notes', 'follow_up_date',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_doctor_name(self, obj):
        return obj.doctor.get_full_name() if obj.doctor else None
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def validate_visit_date(self, value):
        """Validate visit date is not in the future."""
        if value > timezone.now():
            raise serializers.ValidationError("Visit date cannot be in the future.")
        return value


class VitalSignsSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    
    class Meta:
        model = VitalSigns
        fields = [
            'id', 'patient', 'patient_name', 'recorded_by', 'recorded_at',
            'temperature', 'blood_pressure_systolic', 'blood_pressure_diastolic',
            'heart_rate', 'respiratory_rate', 'oxygen_saturation',
            'weight', 'height', 'notes'
        ]
        read_only_fields = ['id', 'recorded_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()


class AllergySerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    
    class Meta:
        model = Allergy
        fields = [
            'id', 'patient', 'patient_name', 'allergen', 'severity',
            'severity_display', 'reaction', 'diagnosed_date', 'is_active',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def validate_allergen(self, value):
        """Validate allergen is not empty."""
        if not value.strip():
            raise serializers.ValidationError("Allergen cannot be empty.")
        return value.strip()


class EmergencyContactSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    relationship_display = serializers.CharField(source='get_relationship_display', read_only=True)
    
    class Meta:
        model = EmergencyContact
        fields = [
            'id', 'patient', 'patient_name', 'name', 'relationship',
            'relationship_display', 'phone_number', 'secondary_phone',
            'email', 'address', 'is_primary', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def validate_phone_number(self, value):
        """Validate phone number format."""
        if not value.isdigit() or len(value) < 10:
            raise serializers.ValidationError("Phone number must be at least 10 digits.")
        return value
    
    def validate_email(self, value):
        """Validate email format if provided."""
        if value and '@' not in value:
            raise serializers.ValidationError("Invalid email format.")
        return value


class MedicalReportSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    uploaded_by_name = serializers.SerializerMethodField()
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalReport
        fields = [
            'id', 'patient', 'patient_name', 'report_type', 'report_type_display',
            'title', 'description', 'file', 'file_url', 'file_size',
            'uploaded_by', 'uploaded_by_name', 'report_date', 'is_confidential',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'file_size', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_uploaded_by_name(self, obj):
        return obj.uploaded_by.get_full_name() if obj.uploaded_by else None
    
    def get_file_url(self, obj):
        if obj.file:
            return obj.file.url
        return None
    
    def validate_file(self, value):
        """Validate file size (max 10MB)."""
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size cannot exceed 10MB.")
        return value


class PrescriptionSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    frequency_display = serializers.CharField(source='get_frequency_display', read_only=True)
    
    class Meta:
        model = Prescription
        fields = [
            'id', 'patient', 'patient_name', 'medical_record', 'doctor',
            'doctor_name', 'medication_name', 'dosage', 'frequency',
            'frequency_display', 'route', 'duration', 'quantity', 'refills',
            'instructions', 'is_active', 'start_date', 'end_date',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_doctor_name(self, obj):
        return obj.doctor.get_full_name() if obj.doctor else None
    
    def validate_medication_name(self, value):
        """Validate medication name is not empty."""
        if not value.strip():
            raise serializers.ValidationError("Medication name cannot be empty.")
        return value.strip()
    
    def validate_end_date(self, value):
        """Validate end date is after start date."""
        if self.initial_data.get('start_date'):
            start_date = self.initial_data['start_date']
            if value and start_date and value < start_date:
                raise serializers.ValidationError("End date must be after start date.")
        return value


class PatientTimelineSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    performed_by_name = serializers.SerializerMethodField()
    event_type_display = serializers.CharField(source='get_event_type_display', read_only=True)
    
    class Meta:
        model = PatientTimeline
        fields = [
            'id', 'patient', 'patient_name', 'event_type', 'event_type_display',
            'title', 'description', 'related_record_id', 'related_record_type',
            'performed_by', 'performed_by_name', 'timestamp', 'metadata',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_performed_by_name(self, obj):
        return obj.performed_by.get_full_name() if obj.performed_by else None
    
    def validate_title(self, value):
        """Validate title is not empty."""
        if not value.strip():
            raise serializers.ValidationError("Title cannot be empty.")
        return value.strip()


class PatientDetailSerializer(PatientSerializer):
    """Detailed patient serializer with nested relationships."""
    allergies = AllergySerializer(many=True, read_only=True)
    emergency_contacts = EmergencyContactSerializer(many=True, read_only=True)
    medical_records = MedicalRecordSerializer(many=True, read_only=True)
    prescriptions = PrescriptionSerializer(many=True, read_only=True)
    vital_signs = VitalSignsSerializer(many=True, read_only=True)
    
    class Meta(PatientSerializer.Meta):
        fields = PatientSerializer.Meta.fields + [
            'allergies', 'emergency_contacts', 'medical_records',
            'prescriptions', 'vital_signs'
        ]
