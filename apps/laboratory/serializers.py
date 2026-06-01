from rest_framework import serializers
from .models import LabTest, LabRequest, LabRequestItem, LabResult


class LabTestSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabTest
        fields = [
            'id', 'name', 'code', 'category', 'description',
            'sample_type', 'normal_range', 'price',
            'preparation_instructions', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class LabRequestItemSerializer(serializers.ModelSerializer):
    lab_test_details = LabTestSerializer(source='lab_test', read_only=True)
    
    class Meta:
        model = LabRequestItem
        fields = [
            'id', 'lab_request', 'lab_test', 'lab_test_details', 'notes'
        ]
        read_only_fields = ['id']


class LabResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = LabResult
        fields = [
            'id', 'lab_request_item', 'result_value', 'is_abnormal',
            'notes', 'performed_by', 'verified_by', 'verified_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class LabRequestSerializer(serializers.ModelSerializer):
    items = LabRequestItemSerializer(many=True, read_only=True)
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    
    class Meta:
        model = LabRequest
        fields = [
            'id', 'request_id', 'patient', 'patient_name', 'doctor',
            'doctor_name', 'appointment', 'priority', 'status',
            'clinical_notes', 'requested_at', 'sample_collected_at',
            'completed_at', 'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name() if obj.doctor else None
