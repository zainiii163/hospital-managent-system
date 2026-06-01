from rest_framework import serializers
from .models import (
    Department, Specialization, Doctor, DoctorSchedule,
    DoctorAvailability, PatientNote, DoctorReport, DoctorProfileStats
)


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = [
            'id', 'name', 'code', 'description', 'floor',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class SpecializationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialization
        fields = [
            'id', 'name', 'code', 'description',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DoctorSerializer(serializers.ModelSerializer):
    user_details = serializers.SerializerMethodField()
    department_name = serializers.SerializerMethodField()
    specializations_list = serializers.SerializerMethodField()
    
    class Meta:
        model = Doctor
        fields = [
            'id', 'user', 'user_details', 'doctor_id', 'department',
            'department_name', 'specializations', 'specializations_list',
            'license_number', 'qualification', 'experience_years',
            'consultation_fee', 'available_from', 'available_to',
            'status', 'bio', 'rating', 'total_reviews',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'rating', 'total_reviews', 'created_at', 'updated_at']
    
    def get_user_details(self, obj):
        return {
            'email': obj.user.email,
            'first_name': obj.user.first_name,
            'last_name': obj.user.last_name,
            'phone_number': obj.user.phone_number,
        }
    
    def get_department_name(self, obj):
        return obj.department.name if obj.department else None
    
    def get_specializations_list(self, obj):
        return [spec.name for spec in obj.specializations.all()]


class DoctorScheduleSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    
    class Meta:
        model = DoctorSchedule
        fields = [
            'id', 'doctor', 'doctor_name', 'day_of_week',
            'start_time', 'end_time', 'is_available'
        ]
        read_only_fields = ['id']
    
    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = DoctorAvailability
        fields = [
            'id', 'doctor', 'doctor_name', 'date', 'start_time',
            'end_time', 'status', 'reason', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()


class PatientNoteSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    patient_id = serializers.SerializerMethodField()

    class Meta:
        model = PatientNote
        fields = [
            'id', 'doctor', 'doctor_name', 'patient', 'patient_name',
            'patient_id', 'note_type', 'title', 'content', 'is_private',
            'is_alert', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()

    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()

    def get_patient_id(self, obj):
        return obj.patient.patient_id


class DoctorReportSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    patient_id = serializers.SerializerMethodField()

    class Meta:
        model = DoctorReport
        fields = [
            'id', 'doctor', 'doctor_name', 'patient', 'patient_name',
            'patient_id', 'report_type', 'title', 'description',
            'file', 'file_size', 'report_date', 'is_confidential',
            'created_at'
        ]
        read_only_fields = ['id', 'file_size', 'created_at']

    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()

    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()

    def get_patient_id(self, obj):
        return obj.patient.patient_id


class DoctorProfileStatsSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    completion_rate = serializers.SerializerMethodField()

    class Meta:
        model = DoctorProfileStats
        fields = [
            'id', 'doctor', 'doctor_name', 'total_patients',
            'total_appointments', 'completed_appointments',
            'cancelled_appointments', 'average_rating',
            'total_reviews', 'total_prescriptions',
            'total_reports', 'completion_rate', 'last_updated'
        ]
        read_only_fields = ['id', 'last_updated']

    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name()

    def get_completion_rate(self, obj):
        if obj.total_appointments > 0:
            return round((obj.completed_appointments / obj.total_appointments) * 100, 2)
        return 0.0


class DoctorDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for doctor profiles with stats."""
    user_details = serializers.SerializerMethodField()
    department_name = serializers.SerializerMethodField()
    specializations_list = serializers.SerializerMethodField()
    schedules = DoctorScheduleSerializer(many=True, read_only=True)
    stats = serializers.SerializerMethodField()

    class Meta:
        model = Doctor
        fields = [
            'id', 'user', 'user_details', 'doctor_id', 'department',
            'department_name', 'specializations', 'specializations_list',
            'license_number', 'qualification', 'experience_years',
            'consultation_fee', 'available_from', 'available_to',
            'status', 'bio', 'rating', 'total_reviews',
            'is_active', 'schedules', 'stats', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'rating', 'total_reviews', 'created_at', 'updated_at']

    def get_user_details(self, obj):
        return {
            'email': obj.user.email,
            'first_name': obj.user.first_name,
            'last_name': obj.user.last_name,
            'phone_number': obj.user.phone_number,
            'profile_picture': obj.user.profile_picture.url if obj.user.profile_picture else None,
        }

    def get_department_name(self, obj):
        return obj.department.name if obj.department else None

    def get_specializations_list(self, obj):
        return [spec.name for spec in obj.specializations.all()]

    def get_stats(self, obj):
        try:
            stats = obj.stats
            return DoctorProfileStatsSerializer(stats).data
        except DoctorProfileStats.DoesNotExist:
            return None
