from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class AIServiceLog(models.Model):
    """Log of AI service calls."""
    SERVICE_TYPE_CHOICES = [
        ('diagnosis', 'Diagnosis Assistance'),
        ('treatment', 'Treatment Recommendation'),
        ('risk_assessment', 'Risk Assessment'),
        ('drug_interaction', 'Drug Interaction Check'),
        ('symptom_analysis', 'Symptom Analysis'),
        ('appointment_optimization', 'Appointment Optimization'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    service_type = models.CharField(
        _('service type'),
        max_length=50,
        choices=SERVICE_TYPE_CHOICES
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_service_logs'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    request_data = models.JSONField(_('request data'))
    response_data = models.JSONField(_('response data'), null=True, blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    error_message = models.TextField(_('error message'), blank=True)
    processing_time_ms = models.IntegerField(
        _('processing time (ms)'),
        null=True,
        blank=True
    )
    model_used = models.CharField(_('model used'), max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_service_logs'
        verbose_name = _('AI Service Log')
        verbose_name_plural = _('AI Service Logs')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.service_type} - {self.created_at}"


class MedicalKnowledgeBase(models.Model):
    """Medical knowledge base for AI services."""
    CATEGORY_CHOICES = [
        ('symptoms', 'Symptoms'),
        ('diseases', 'Diseases'),
        ('treatments', 'Treatments'),
        ('medications', 'Medications'),
        ('guidelines', 'Guidelines'),
    ]

    category = models.CharField(
        _('category'),
        max_length=20,
        choices=CATEGORY_CHOICES
    )
    title = models.CharField(_('title'), max_length=500)
    content = models.TextField(_('content'))
    keywords = models.TextField(_('keywords'), blank=True)
    confidence_score = models.FloatField(_('confidence score'), default=0.0)
    source = models.CharField(_('source'), max_length=200, blank=True)
    is_active = models.BooleanField(_('active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'medical_knowledge_base'
        verbose_name = _('Medical Knowledge Base')
        verbose_name_plural = _('Medical Knowledge Base')
        ordering = ['-confidence_score', 'title']

    def __str__(self):
        return self.title


class AIModelTraining(models.Model):
    """AI model training records."""
    model_name = models.CharField(_('model name'), max_length=200)
    model_version = models.CharField(_('model version'), max_length=50)
    training_data_size = models.IntegerField(_('training data size'))
    accuracy = models.FloatField(_('accuracy'), null=True, blank=True)
    precision = models.FloatField(_('precision'), null=True, blank=True)
    recall = models.FloatField(_('recall'), null=True, blank=True)
    f1_score = models.FloatField(_('F1 score'), null=True, blank=True)
    training_time_minutes = models.IntegerField(_('training time (minutes)'))
    model_path = models.CharField(_('model path'), max_length=500)
    parameters = models.JSONField(_('parameters'), default=dict)
    is_active = models.BooleanField(_('active'), default=False)
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_model_training'
        verbose_name = _('AI Model Training')
        verbose_name_plural = _('AI Model Training')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.model_name} v{self.model_version}"


class AIMedicalReport(models.Model):
    """Medical reports uploaded for AI analysis."""
    REPORT_TYPE_CHOICES = [
        ('lab_report', 'Lab Report'),
        ('prescription', 'Prescription'),
        ('radiology', 'Radiology Report'),
        ('pathology', 'Pathology Report'),
        ('discharge_summary', 'Discharge Summary'),
        ('other', 'Other'),
    ]

    FILE_TYPE_CHOICES = [
        ('pdf', 'PDF'),
        ('image', 'Image'),
    ]

    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.CASCADE,
        related_name='ai_medical_reports'
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='ai_uploaded_reports'
    )
    report_type = models.CharField(
        _('report type'),
        max_length=50,
        choices=REPORT_TYPE_CHOICES
    )
    file_type = models.CharField(
        _('file type'),
        max_length=20,
        choices=FILE_TYPE_CHOICES
    )
    file = models.FileField(
        _('file'),
        upload_to='medical_reports/%Y/%m/%d/'
    )
    file_name = models.CharField(_('file name'), max_length=255)
    file_size = models.IntegerField(_('file size (bytes)'))
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='uploaded'
    )
    extracted_text = models.TextField(_('extracted text'), blank=True)
    error_message = models.TextField(_('error message'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ai_medical_reports'
        verbose_name = _('AI Medical Report')
        verbose_name_plural = _('AI Medical Reports')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.file_name} - {self.patient}"


class AIReportAnalysis(models.Model):
    """AI analysis results for medical reports."""
    report = models.OneToOneField(
        AIMedicalReport,
        on_delete=models.CASCADE,
        related_name='analysis'
    )
    summary = models.TextField(_('summary'))
    patient_friendly_explanation = models.TextField(
        _('patient friendly explanation')
    )
    abnormal_values = models.JSONField(
        _('abnormal values'),
        default=list,
        blank=True
    )
    normal_values = models.JSONField(
        _('normal values'),
        default=list,
        blank=True
    )
    recommendations = models.TextField(_('recommendations'), blank=True)
    follow_up_actions = models.JSONField(
        _('follow up actions'),
        default=list,
        blank=True
    )
    confidence_score = models.FloatField(
        _('confidence score'),
        default=0.0
    )
    processing_time_ms = models.IntegerField(
        _('processing time (ms)'),
        null=True,
        blank=True
    )
    ai_model_used = models.CharField(
        _('AI model used'),
        max_length=100,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_report_analysis'
        verbose_name = _('AI Report Analysis')
        verbose_name_plural = _('AI Report Analyses')
        ordering = ['-created_at']

    def __str__(self):
        return f"Analysis for {self.report.file_name}"


class ChatSession(models.Model):
    """Chat session for AI healthcare chatbot."""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('closed', 'Closed'),
        ('archived', 'Archived'),
    ]

    session_id = models.CharField(_('session ID'), max_length=100, unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chat_sessions'
    )
    patient = models.ForeignKey(
        'patients.Patient',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chat_sessions'
    )
    ip_address = models.GenericIPAddressField(_('IP address'), null=True, blank=True)
    user_agent = models.TextField(_('user agent'), blank=True)
    status = models.CharField(
        _('status'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    message_count = models.IntegerField(_('message count'), default=0)
    last_activity = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'chat_sessions'
        verbose_name = _('Chat Session')
        verbose_name_plural = _('Chat Sessions')
        ordering = ['-last_activity']

    def __str__(self):
        return f"Session {self.session_id}"

    def increment_message_count(self):
        self.message_count += 1
        self.save(update_fields=['message_count', 'last_activity'])


class ChatMessage(models.Model):
    """Individual chat messages in a session."""
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]

    CATEGORY_CHOICES = [
        ('faq', 'FAQ'),
        ('appointment', 'Appointment'),
        ('medicine', 'Medicine'),
        ('hospital_info', 'Hospital Information'),
        ('patient_assistance', 'Patient Assistance'),
        ('general', 'General'),
    ]

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    role = models.CharField(
        _('role'),
        max_length=20,
        choices=ROLE_CHOICES
    )
    content = models.TextField(_('content'))
    category = models.CharField(
        _('category'),
        max_length=30,
        choices=CATEGORY_CHOICES,
        default='general'
    )
    tokens_used = models.IntegerField(_('tokens used'), null=True, blank=True)
    processing_time_ms = models.IntegerField(
        _('processing time (ms)'),
        null=True,
        blank=True
    )
    is_flagged = models.BooleanField(_('flagged for moderation'), default=False)
    moderation_reason = models.TextField(_('moderation reason'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_messages'
        verbose_name = _('Chat Message')
        verbose_name_plural = _('Chat Messages')
        ordering = ['created_at']

    def __str__(self):
        return f"{self.role}: {self.content[:50]}..."


class ChatbotKnowledge(models.Model):
    """Knowledge base entries for the healthcare chatbot."""
    CATEGORY_CHOICES = [
        ('faq', 'FAQ'),
        ('appointment', 'Appointment'),
        ('medicine', 'Medicine'),
        ('hospital_info', 'Hospital Information'),
        ('services', 'Services'),
        ('policies', 'Policies'),
        ('emergency', 'Emergency'),
    ]

    category = models.CharField(
        _('category'),
        max_length=30,
        choices=CATEGORY_CHOICES
    )
    question = models.CharField(_('question'), max_length=500)
    answer = models.TextField(_('answer'))
    keywords = models.TextField(_('keywords'), blank=True)
    priority = models.IntegerField(_('priority'), default=0)
    is_active = models.BooleanField(_('active'), default=True)
    usage_count = models.IntegerField(_('usage count'), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='chatbot_knowledge'
    )

    class Meta:
        db_table = 'chatbot_knowledge'
        verbose_name = _('Chatbot Knowledge')
        verbose_name_plural = _('Chatbot Knowledge')
        ordering = ['-priority', 'category']

    def __str__(self):
        return self.question

    def increment_usage(self):
        self.usage_count += 1
        self.save(update_fields=['usage_count'])


class ChatbotFeedback(models.Model):
    """User feedback on chatbot responses."""
    RATING_CHOICES = [
        (1, '1 - Very Poor'),
        (2, '2 - Poor'),
        (3, '3 - Neutral'),
        (4, '4 - Good'),
        (5, '5 - Excellent'),
    ]

    message = models.ForeignKey(
        ChatMessage,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    rating = models.IntegerField(
        _('rating'),
        choices=RATING_CHOICES,
        null=True,
        blank=True
    )
    is_helpful = models.BooleanField(_('helpful'), null=True, blank=True)
    comment = models.TextField(_('comment'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chatbot_feedback'
        verbose_name = _('Chatbot Feedback')
        verbose_name_plural = _('Chatbot Feedback')
        ordering = ['-created_at']

    def __str__(self):
        return f"Feedback for message {self.message.id}"
