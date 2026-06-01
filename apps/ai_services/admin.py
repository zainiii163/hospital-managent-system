"""
Admin configuration for AI Services app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    AIServiceLog, MedicalKnowledgeBase, AIModelTraining,
    AIMedicalReport, AIReportAnalysis, ChatSession,
    ChatMessage, ChatbotKnowledge, ChatbotFeedback
)


@admin.register(AIServiceLog)
class AIServiceLogAdmin(admin.ModelAdmin):
    """Admin interface for AI Service Logs."""
    list_display = [
        'id', 'service_type', 'status', 'user', 'processing_time_ms',
        'model_used', 'created_at'
    ]
    list_filter = ['service_type', 'status', 'model_used', 'created_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'error_message']
    readonly_fields = [
        'id', 'created_at', 'processing_time_ms', 'model_used',
        'request_data', 'response_data'
    ]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('service_type', 'status', 'user', 'patient')
        }),
        ('Request/Response Data', {
            'fields': ('request_data', 'response_data'),
            'classes': ('collapse',)
        }),
        ('Processing Details', {
            'fields': ('processing_time_ms', 'model_used', 'error_message')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def has_add_permission(self, request):
        return False  # Logs are created automatically


@admin.register(MedicalKnowledgeBase)
class MedicalKnowledgeBaseAdmin(admin.ModelAdmin):
    """Admin interface for Medical Knowledge Base."""
    list_display = [
        'id', 'title', 'category', 'confidence_score', 'is_active', 'created_at'
    ]
    list_filter = ['category', 'is_active', 'created_at']
    search_fields = ['title', 'keywords', 'content', 'source']
    list_editable = ['is_active', 'confidence_score']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-confidence_score', 'title']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'title', 'is_active')
        }),
        ('Content', {
            'fields': ('content', 'keywords', 'source')
        }),
        ('Scoring', {
            'fields': ('confidence_score',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_entries', 'deactivate_entries']
    
    def activate_entries(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} entries activated.')
    activate_entries.short_description = 'Activate selected entries'
    
    def deactivate_entries(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} entries deactivated.')
    deactivate_entries.short_description = 'Deactivate selected entries'


@admin.register(AIModelTraining)
class AIModelTrainingAdmin(admin.ModelAdmin):
    """Admin interface for AI Model Training records."""
    list_display = [
        'id', 'model_name', 'model_version', 'is_active', 'accuracy',
        'training_time_minutes', 'trained_by', 'created_at'
    ]
    list_filter = ['is_active', 'created_at', 'trained_by']
    search_fields = ['model_name', 'model_version', 'trained_by__email']
    list_editable = ['is_active']
    readonly_fields = [
        'id', 'created_at', 'training_data_size', 'training_time_minutes'
    ]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Model Information', {
            'fields': ('model_name', 'model_version', 'is_active')
        }),
        ('Training Details', {
            'fields': ('training_data_size', 'training_time_minutes', 'model_path')
        }),
        ('Performance Metrics', {
            'fields': ('accuracy', 'precision', 'recall', 'f1_score')
        }),
        ('Parameters', {
            'fields': ('parameters',),
            'classes': ('collapse',)
        }),
        ('Training Metadata', {
            'fields': ('trained_by', 'created_at')
        }),
    )
    
    actions = ['activate_model', 'deactivate_model']
    
    def activate_model(self, request, queryset):
        # Deactivate all other models first
        AIModelTraining.objects.update(is_active=False)
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} model(s) activated. Other models deactivated.')
    activate_model.short_description = 'Activate selected model (deactivates others)'
    
    def deactivate_model(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} model(s) deactivated.')
    deactivate_model.short_description = 'Deactivate selected model'


@admin.register(AIMedicalReport)
class AIMedicalReportAdmin(admin.ModelAdmin):
    """Admin interface for AI Medical Reports."""
    list_display = [
        'id', 'file_name', 'report_type', 'file_type', 'patient',
        'uploaded_by', 'status', 'file_size', 'created_at'
    ]
    list_filter = ['report_type', 'file_type', 'status', 'created_at']
    search_fields = ['file_name', 'patient__user__first_name', 'patient__user__last_name']
    readonly_fields = [
        'id', 'file_size', 'extracted_text', 'error_message',
        'created_at', 'updated_at'
    ]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('patient', 'uploaded_by', 'report_type', 'file_type')
        }),
        ('File Information', {
            'fields': ('file', 'file_name', 'file_size')
        }),
        ('Processing Status', {
            'fields': ('status', 'error_message')
        }),
        ('Extracted Data', {
            'fields': ('extracted_text',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['reprocess_reports', 'delete_failed_reports']
    
    def reprocess_reports(self, request, queryset):
        """Trigger re-processing of selected reports."""
        from .tasks import process_ai_medical_report
        count = 0
        for report in queryset.filter(status__in=['failed', 'completed']):
            report.status = 'uploaded'
            report.error_message = ''
            report.save()
            process_ai_medical_report.delay(report.id)
            count += 1
        self.message_user(request, f'{count} report(s) queued for re-processing.')
    reprocess_reports.short_description = 'Re-process selected reports'
    
    def delete_failed_reports(self, request, queryset):
        """Delete failed reports."""
        count = queryset.filter(status='failed').count()
        queryset.filter(status='failed').delete()
        self.message_user(request, f'{count} failed report(s) deleted.')
    delete_failed_reports.short_description = 'Delete failed reports'


@admin.register(AIReportAnalysis)
class AIReportAnalysisAdmin(admin.ModelAdmin):
    """Admin interface for AI Report Analysis."""
    list_display = [
        'id', 'report_file_name', 'report_status', 'confidence_score',
        'ai_model_used', 'processing_time_ms', 'created_at'
    ]
    list_filter = ['report__report_type', 'report__status', 'created_at']
    search_fields = ['report__file_name', 'summary']
    readonly_fields = [
        'id', 'report', 'summary', 'patient_friendly_explanation',
        'abnormal_values', 'normal_values', 'recommendations',
        'follow_up_actions', 'confidence_score', 'processing_time_ms',
        'ai_model_used', 'created_at'
    ]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Report Information', {
            'fields': ('report',)
        }),
        ('Analysis Results', {
            'fields': ('summary', 'patient_friendly_explanation')
        }),
        ('Values', {
            'fields': ('abnormal_values', 'normal_values'),
            'classes': ('collapse',)
        }),
        ('Recommendations', {
            'fields': ('recommendations', 'follow_up_actions')
        }),
        ('Processing Details', {
            'fields': ('confidence_score', 'processing_time_ms', 'ai_model_used')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def report_file_name(self, obj):
        return obj.report.file_name if obj.report else 'N/A'
    report_file_name.short_description = 'Report File'
    
    def report_status(self, obj):
        status = obj.report.status if obj.report else 'N/A'
        color_map = {
            'completed': 'green',
            'processing': 'orange',
            'failed': 'red',
            'uploaded': 'blue'
        }
        color = color_map.get(status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            status.upper()
        )


# Chatbot Admin Interfaces

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    """Admin interface for Chat Sessions."""
    list_display = [
        'id', 'session_id', 'user', 'patient', 'status',
        'message_count', 'duration', 'last_activity'
    ]
    list_filter = ['status', 'started_at']
    search_fields = ['session_id', 'user__email', 'user__first_name', 'user__last_name', 'ip_address']
    readonly_fields = [
        'id', 'session_id', 'started_at', 'ended_at',
        'message_count', 'last_activity', 'duration_display'
    ]
    date_hierarchy = 'started_at'
    ordering = ['-last_activity']
    
    fieldsets = (
        ('Session Information', {
            'fields': ('session_id', 'status', 'user', 'patient')
        }),
        ('Client Information', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Activity', {
            'fields': ('message_count', 'started_at', 'ended_at', 'last_activity', 'duration_display')
        }),
    )
    
    def duration(self, obj):
        if obj.ended_at:
            return f"{int((obj.ended_at - obj.started_at).total_seconds() / 60)} min"
        return f"{int((obj.last_activity - obj.started_at).total_seconds() / 60)} min"
    duration.short_description = 'Duration'
    
    def duration_display(self, obj):
        return self.duration(obj)
    duration_display.short_description = 'Duration'
    
    def has_add_permission(self, request):
        return False  # Sessions are created automatically
    
    actions = ['close_sessions', 'archive_sessions']
    
    def close_sessions(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='active').update(
            status='closed',
            ended_at=timezone.now()
        )
        self.message_user(request, f'{updated} session(s) closed.')
    close_sessions.short_description = 'Close selected sessions'
    
    def archive_sessions(self, request, queryset):
        updated = queryset.update(status='archived')
        self.message_user(request, f'{updated} session(s) archived.')
    archive_sessions.short_description = 'Archive selected sessions'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    """Admin interface for Chat Messages."""
    list_display = [
        'id', 'session', 'role', 'category_preview', 'content_preview',
        'tokens_used', 'processing_time_ms', 'is_flagged', 'created_at'
    ]
    list_filter = ['role', 'category', 'is_flagged', 'created_at']
    search_fields = ['content', 'session__session_id']
    readonly_fields = [
        'id', 'created_at', 'tokens_used', 'processing_time_ms'
    ]
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Message Information', {
            'fields': ('session', 'role', 'category')
        }),
        ('Content', {
            'fields': ('content',)
        }),
        ('Processing Details', {
            'fields': ('tokens_used', 'processing_time_ms')
        }),
        ('Moderation', {
            'fields': ('is_flagged', 'moderation_reason')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'
    
    def category_preview(self, obj):
        color_map = {
            'faq': 'blue',
            'appointment': 'green',
            'medicine': 'purple',
            'hospital_info': 'orange',
            'patient_assistance': 'cyan',
            'general': 'gray'
        }
        color = color_map.get(obj.category, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.category.upper()
        )
    category_preview.short_description = 'Category'
    
    def has_add_permission(self, request):
        return False  # Messages are created automatically


@admin.register(ChatbotKnowledge)
class ChatbotKnowledgeAdmin(admin.ModelAdmin):
    """Admin interface for Chatbot Knowledge Base."""
    list_display = [
        'id', 'question_preview', 'category', 'priority',
        'is_active', 'usage_count', 'created_by', 'created_at'
    ]
    list_filter = ['category', 'is_active', 'priority', 'created_at']
    search_fields = ['question', 'answer', 'keywords']
    list_editable = ['is_active', 'priority']
    readonly_fields = ['id', 'usage_count', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-priority', '-usage_count', 'created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'question', 'priority', 'is_active')
        }),
        ('Content', {
            'fields': ('answer', 'keywords')
        }),
        ('Usage', {
            'fields': ('usage_count',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def question_preview(self, obj):
        return obj.question[:80] + '...' if len(obj.question) > 80 else obj.question
    question_preview.short_description = 'Question'
    
    actions = ['activate_entries', 'deactivate_entries', 'increase_priority', 'decrease_priority']
    
    def activate_entries(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} entries activated.')
    activate_entries.short_description = 'Activate selected entries'
    
    def deactivate_entries(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} entries deactivated.')
    deactivate_entries.short_description = 'Deactivate selected entries'
    
    def increase_priority(self, request, queryset):
        for entry in queryset:
            entry.priority += 1
            entry.save()
        self.message_user(request, f'Priority increased for {queryset.count()} entries.')
    increase_priority.short_description = 'Increase priority'
    
    def decrease_priority(self, request, queryset):
        for entry in queryset:
            entry.priority = max(0, entry.priority - 1)
            entry.save()
        self.message_user(request, f'Priority decreased for {queryset.count()} entries.')
    decrease_priority.short_description = 'Decrease priority'


@admin.register(ChatbotFeedback)
class ChatbotFeedbackAdmin(admin.ModelAdmin):
    """Admin interface for Chatbot Feedback."""
    list_display = [
        'id', 'message', 'rating_display', 'is_helpful_display',
        'comment_preview', 'created_at'
    ]
    list_filter = ['rating', 'is_helpful', 'created_at']
    search_fields = ['comment', 'message__content']
    readonly_fields = ['id', 'created_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Feedback Information', {
            'fields': ('message', 'rating', 'is_helpful')
        }),
        ('Comment', {
            'fields': ('comment',)
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )
    
    def rating_display(self, obj):
        if obj.rating:
            stars = '★' * obj.rating + '☆' * (5 - obj.rating)
            return format_html(
                '<span style="color: gold; font-size: 16px;">{}</span>',
                stars
            )
        return 'N/A'
    rating_display.short_description = 'Rating'
    
    def is_helpful_display(self, obj):
        if obj.is_helpful is True:
            return format_html(
                '<span style="color: green; font-weight: bold;">YES</span>'
            )
        elif obj.is_helpful is False:
            return format_html(
                '<span style="color: red; font-weight: bold;">NO</span>'
            )
        return 'N/A'
    is_helpful_display.short_description = 'Helpful'
    
    def comment_preview(self, obj):
        return obj.comment[:80] + '...' if obj.comment and len(obj.comment) > 80 else (obj.comment or '')
    comment_preview.short_description = 'Comment'
    
    def has_add_permission(self, request):
        return True  # Feedback can be added via admin
