from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AIServiceLogListView,
    MedicalKnowledgeBaseListCreateView,
    MedicalKnowledgeBaseDetailView,
    AIModelTrainingListCreateView,
    AIModelTrainingDetailView,
    symptom_checker,
    symptom_checker_page,
    medical_reports_page,
    follow_up_questions,
    condition_explanation,
    treatment_recommendation,
    risk_assessment,
    AIMedicalReportViewSet,
    AIReportAnalysisViewSet,
    chatbot_message,
    chatbot_page,
    ChatSessionViewSet,
    ChatMessageViewSet,
    ChatbotKnowledgeViewSet,
    ChatbotFeedbackViewSet
)

# Create router for viewsets
router = DefaultRouter()
router.register(r'reports', AIMedicalReportViewSet, basename='ai_medical_report')
router.register(r'analyses', AIReportAnalysisViewSet, basename='ai_report_analysis')
router.register(r'chatbot/sessions', ChatSessionViewSet, basename='chatbot_session')
router.register(r'chatbot/messages', ChatMessageViewSet, basename='chatbot_message')
router.register(r'chatbot/knowledge', ChatbotKnowledgeViewSet, basename='chatbot_knowledge')
router.register(r'chatbot/feedback', ChatbotFeedbackViewSet, basename='chatbot_feedback')

app_name = 'ai_services'

urlpatterns = [
    # AI Module Frontend Pages
    path('chatbot/', chatbot_page, name='chatbot_page'),
    path('report-analyzer/', medical_reports_page, name='medical_reports_page'),
    path('symptom-checker/', symptom_checker_page, name='symptom_checker_page'),
    
    # AI API Endpoints
    path('api/', include(router.urls)),
    path('api/symptom-checker/', symptom_checker, name='symptom_checker'),
    path('api/follow-up-questions/', follow_up_questions, name='follow_up_questions'),
    path('api/condition-explanation/', condition_explanation, name='condition_explanation'),
    path('api/treatment/', treatment_recommendation, name='treatment_recommendation'),
    path('api/risk-assessment/', risk_assessment, name='risk_assessment'),
    path('api/chatbot/message/', chatbot_message, name='chatbot_message'),
    path('api/knowledge-base/', MedicalKnowledgeBaseListCreateView.as_view(), name='knowledge_base'),
    path('api/knowledge-base/<int:pk>/', MedicalKnowledgeBaseDetailView.as_view(), name='knowledge_base_detail'),
    path('api/model-training/', AIModelTrainingListCreateView.as_view(), name='model_training'),
    path('api/model-training/<int:pk>/', AIModelTrainingDetailView.as_view(), name='model_training_detail'),
    path('api/logs/', AIServiceLogListView.as_view(), name='ai_logs'),
]
