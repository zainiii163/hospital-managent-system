from rest_framework import serializers
from .models import (
    AIServiceLog, MedicalKnowledgeBase, AIModelTraining,
    AIMedicalReport, AIReportAnalysis, ChatSession,
    ChatMessage, ChatbotKnowledge, ChatbotFeedback
)


class AIServiceLogSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = AIServiceLog
        fields = [
            'id', 'service_type', 'patient', 'patient_name', 'user',
            'user_name', 'request_data', 'response_data', 'status',
            'error_message', 'processing_time_ms', 'model_used',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name() if obj.patient else None
    
    def get_user_name(self, obj):
        return obj.user.get_full_name() if obj.user else None


class MedicalKnowledgeBaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicalKnowledgeBase
        fields = [
            'id', 'category', 'title', 'content', 'keywords',
            'confidence_score', 'source', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AIModelTrainingSerializer(serializers.ModelSerializer):
    trained_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = AIModelTraining
        fields = [
            'id', 'model_name', 'model_version', 'training_data_size',
            'accuracy', 'precision', 'recall', 'f1_score',
            'training_time_minutes', 'model_path', 'parameters',
            'is_active', 'trained_by', 'trained_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_trained_by_name(self, obj):
        return obj.trained_by.get_full_name() if obj.trained_by else None


class SymptomCheckerSerializer(serializers.Serializer):
    """Serializer for symptom checker requests."""
    symptoms = serializers.CharField(
        max_length=2000,
        help_text="Patient's symptom description"
    )
    patient_id = serializers.CharField(
        required=False,
        allow_null=True,
        allow_blank=True,
        help_text="Patient database ID or patient_id (e.g. PAT001) — loads real medical records"
    )
    patient_age = serializers.IntegerField(
        required=False,
        allow_null=True,
        min_value=0,
        max_value=150,
        help_text="Patient's age (optional)"
    )
    patient_gender = serializers.ChoiceField(
        choices=['male', 'female', 'other', 'prefer not to say'],
        required=False,
        allow_null=True,
        help_text="Patient's gender (optional)"
    )
    additional_context = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=1000,
        help_text="Additional medical context"
    )
    conversation_history = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        allow_null=True,
        help_text="Previous conversation history"
    )
    
    def validate_symptoms(self, value):
        """Validate symptoms input."""
        if not value or not value.strip():
            raise serializers.ValidationError("Symptom description cannot be empty")
        if len(value) < 10:
            raise serializers.ValidationError("Please provide more detail about your symptoms")
        if len(value) > 2000:
            raise serializers.ValidationError("Symptom description is too long")
        return value.strip()


class FollowUpQuestionSerializer(serializers.Serializer):
    """Serializer for follow-up question requests."""
    symptoms = serializers.CharField(max_length=2000)
    current_analysis = serializers.DictField()


class ConditionExplanationSerializer(serializers.Serializer):
    """Serializer for condition explanation requests."""
    condition_name = serializers.CharField(max_length=200)
    detail_level = serializers.ChoiceField(
        choices=['basic', 'moderate', 'detailed'],
        default='moderate'
    )


class AIMedicalReportSerializer(serializers.ModelSerializer):
    """Serializer for AIMedicalReport model."""
    patient_name = serializers.SerializerMethodField()
    uploaded_by_name = serializers.SerializerMethodField()
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = AIMedicalReport
        fields = [
            'id', 'patient', 'patient_name', 'uploaded_by', 'uploaded_by_name',
            'report_type', 'file_type', 'file', 'file_url', 'file_name',
            'file_size', 'status', 'extracted_text', 'error_message',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'extracted_text', 'status', 'error_message', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name() if obj.patient else None
    
    def get_uploaded_by_name(self, obj):
        return obj.uploaded_by.get_full_name() if obj.uploaded_by else None
    
    def get_file_url(self, obj):
        if obj.file:
            return obj.file.url
        return None
    
    def validate_file(self, value):
        """Validate file upload."""
        max_size = 10 * 1024 * 1024  # 10MB
        if value.size > max_size:
            raise serializers.ValidationError("File size cannot exceed 10MB")
        return value


class AIMedicalReportUploadSerializer(serializers.Serializer):
    """Serializer for uploading medical reports."""
    file = serializers.FileField(
        help_text="Medical report file (PDF or Image)"
    )
    report_type = serializers.ChoiceField(
        choices=AIMedicalReport.REPORT_TYPE_CHOICES,
        help_text="Type of medical report"
    )
    patient_id = serializers.IntegerField(
        help_text="Patient ID"
    )
    
    def validate_file(self, value):
        """Validate file type and size."""
        max_size = 10 * 1024 * 1024  # 10MB
        if value.size > max_size:
            raise serializers.ValidationError("File size cannot exceed 10MB")
        
        # Check file type
        file_extension = value.name.split('.')[-1].lower()
        allowed_extensions = ['pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp', 'gif']
        if file_extension not in allowed_extensions:
            raise serializers.ValidationError(
                f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        return value


class AIReportAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for AIReportAnalysis model."""
    report_file_name = serializers.SerializerMethodField()
    report_status = serializers.SerializerMethodField()
    
    class Meta:
        model = AIReportAnalysis
        fields = [
            'id', 'report', 'report_file_name', 'report_status',
            'summary', 'patient_friendly_explanation', 'abnormal_values',
            'normal_values', 'recommendations', 'follow_up_actions',
            'confidence_score', 'processing_time_ms', 'ai_model_used',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_report_file_name(self, obj):
        return obj.report.file_name if obj.report else None
    
    def get_report_status(self, obj):
        return obj.report.status if obj.report else None


class AIReportAnalysisDetailSerializer(AIReportAnalysisSerializer):
    """Detailed serializer with report information."""
    report = AIMedicalReportSerializer(read_only=True)
    
    class Meta(AIReportAnalysisSerializer.Meta):
        fields = AIReportAnalysisSerializer.Meta.fields


# Chatbot Serializers

class ChatSessionSerializer(serializers.ModelSerializer):
    """Serializer for ChatSession model."""
    user_name = serializers.SerializerMethodField()
    patient_name = serializers.SerializerMethodField()
    duration_minutes = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatSession
        fields = [
            'id', 'session_id', 'user', 'user_name', 'patient',
            'patient_name', 'ip_address', 'status', 'started_at',
            'ended_at', 'message_count', 'last_activity', 'duration_minutes'
        ]
        read_only_fields = ['id', 'session_id', 'started_at', 'last_activity', 'message_count']
    
    def get_user_name(self, obj):
        return obj.user.get_full_name() if obj.user else None
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name() if obj.patient else None
    
    def get_duration_minutes(self, obj):
        if obj.ended_at:
            return int((obj.ended_at - obj.started_at).total_seconds() / 60)
        return int((obj.last_activity - obj.started_at).total_seconds() / 60)


class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer for ChatMessage model."""
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'session', 'role', 'content', 'category',
            'tokens_used', 'processing_time_ms', 'is_flagged',
            'moderation_reason', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'tokens_used', 'processing_time_ms']


class ChatbotKnowledgeSerializer(serializers.ModelSerializer):
    """Serializer for ChatbotKnowledge model."""
    created_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatbotKnowledge
        fields = [
            'id', 'category', 'question', 'answer', 'keywords',
            'priority', 'is_active', 'usage_count', 'created_at',
            'updated_at', 'created_by', 'created_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'usage_count']
    
    def get_created_by_name(self, obj):
        return obj.created_by.get_full_name() if obj.created_by else None


class ChatbotFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for ChatbotFeedback model."""
    class Meta:
        model = ChatbotFeedback
        fields = [
            'id', 'message', 'rating', 'is_helpful', 'comment', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ChatbotMessageSerializer(serializers.Serializer):
    """Serializer for sending chatbot messages."""
    message = serializers.CharField(
        max_length=2000,
        help_text="User message to the chatbot"
    )
    session_id = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        help_text="Existing session ID (optional)"
    )
    
    def validate_message(self, value):
        """Validate message input."""
        if not value or not value.strip():
            raise serializers.ValidationError("Message cannot be empty")
        if len(value) < 2:
            raise serializers.ValidationError("Message is too short")
        if len(value) > 2000:
            raise serializers.ValidationError("Message is too long (max 2000 characters)")
        return value.strip()


class ChatbotResponseSerializer(serializers.Serializer):
    """Serializer for chatbot responses."""
    response = serializers.CharField()
    category = serializers.CharField()
    session_id = serializers.CharField()
    tokens_used = serializers.IntegerField(allow_null=True)
    processing_time_ms = serializers.IntegerField()
    knowledge_used = serializers.BooleanField()
    fallback = serializers.BooleanField(default=False)
