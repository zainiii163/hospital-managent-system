from rest_framework import generics, status, viewsets
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, action
from django_ratelimit.decorators import ratelimit
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from apps.authentication.decorators import role_required
from apps.authentication.permissions import (
    IsAdmin,
    IsAdminOrDoctorOrPatientAI,
    CanViewAuditLogs,
)
from apps.authentication.queryset_filters import filter_ai_logs_queryset
from django.contrib.auth import get_user_model
import json
import time
import os
from .models import (
    AIServiceLog, MedicalKnowledgeBase, AIModelTraining,
    AIMedicalReport, AIReportAnalysis, ChatSession,
    ChatMessage, ChatbotKnowledge, ChatbotFeedback
)
from .serializers import (
    AIServiceLogSerializer,
    MedicalKnowledgeBaseSerializer,
    AIModelTrainingSerializer,
    SymptomCheckerSerializer,
    FollowUpQuestionSerializer,
    ConditionExplanationSerializer,
    AIMedicalReportSerializer,
    AIMedicalReportUploadSerializer,
    AIReportAnalysisSerializer,
    AIReportAnalysisDetailSerializer,
    ChatSessionSerializer,
    ChatMessageSerializer,
    ChatbotKnowledgeSerializer,
    ChatbotFeedbackSerializer,
    ChatbotMessageSerializer,
    ChatbotResponseSerializer
)
from .services import SymptomCheckerService
from .services.chatbot_service import ChatbotService
from .services.openai_client import OpenAIClient
from .services.patient_context import merge_patient_context_into_request, get_patient_by_id

User = get_user_model()

class AIServiceLogListView(generics.ListAPIView):
    """List AI service logs."""
    queryset = AIServiceLog.objects.select_related('patient', 'user').all()
    serializer_class = AIServiceLogSerializer
    permission_classes = [IsAuthenticated, CanViewAuditLogs]
    filterset_fields = ['service_type', 'status']
    ordering_fields = ['created_at']

    def get_queryset(self):
        return filter_ai_logs_queryset(self.request.user, super().get_queryset())


class MedicalKnowledgeBaseListCreateView(generics.ListCreateAPIView):
    """List and create knowledge base entries."""
    queryset = MedicalKnowledgeBase.objects.all()
    serializer_class = MedicalKnowledgeBaseSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    filterset_fields = ['category', 'is_active']
    search_fields = ['title', 'keywords', 'content']
    ordering_fields = ['confidence_score', 'created_at']


class MedicalKnowledgeBaseDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete knowledge base entry."""
    queryset = MedicalKnowledgeBase.objects.all()
    serializer_class = MedicalKnowledgeBaseSerializer
    permission_classes = [IsAuthenticated, IsAdmin]


class AIModelTrainingListCreateView(generics.ListCreateAPIView):
    """List and create AI model training records."""
    queryset = AIModelTraining.objects.select_related('trained_by').all()
    serializer_class = AIModelTrainingSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['is_active']
    ordering_fields = ['created_at']


class AIModelTrainingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete AI model training record."""
    queryset = AIModelTraining.objects.select_related('trained_by').all()
    serializer_class = AIModelTrainingSerializer
    permission_classes = [IsAuthenticated]


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ratelimit(key='ip', rate='10/hour', method='POST')
def symptom_checker(request):
    """AI-powered symptom checker with OpenAI integration."""
    start_time = time.time()
    
    serializer = SymptomCheckerSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    # Load real patient data from database when patient_id provided
    data = merge_patient_context_into_request(dict(data))
    patient = get_patient_by_id(data.get('patient_id')) if data.get('patient_id') else None
    
    # Create service log
    log = AIServiceLog.objects.create(
        service_type='symptom_analysis',
        user=request.user,
        patient=patient,
        request_data={k: v for k, v in data.items() if not k.startswith('_')},
        status='processing'
    )
    
    try:
        # Initialize symptom checker service
        service = SymptomCheckerService()
        
        # Analyze symptoms
        response_data = service.analyze_symptoms(
            symptoms=data['symptoms'],
            patient_age=data.get('patient_age'),
            patient_gender=data.get('patient_gender'),
            additional_context=data.get('additional_context'),
            conversation_history=data.get('conversation_history')
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        if response_data.get('success'):
            log.response_data = response_data
            log.status = 'completed'
            log.processing_time_ms = processing_time
            log.model_used = response_data.get('metadata', {}).get('model', 'gpt-4')
            log.save()
            
            return Response(response_data)
        else:
            log.status = 'failed'
            log.error_message = response_data.get('error', {}).get('message', 'Unknown error')
            log.save()
            
            return Response(
                response_data,
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        log.status = 'failed'
        log.error_message = str(e)
        log.save()
        
        return Response(
            {'error': {'type': 'service_error', 'message': str(e)}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ratelimit(key='ip', rate='20/hour', method='POST')
def follow_up_questions(request):
    """Generate follow-up questions based on symptom analysis."""
    serializer = FollowUpQuestionSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    try:
        service = SymptomCheckerService()
        response = service.get_follow_up_questions(
            symptoms=data['symptoms'],
            current_analysis=data['current_analysis']
        )
        
        return Response(response)
        
    except Exception as e:
        return Response(
            {'error': {'type': 'service_error', 'message': str(e)}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@ratelimit(key='ip', rate='30/hour', method='POST')
def condition_explanation(request):
    """Get detailed explanation of a medical condition."""
    serializer = ConditionExplanationSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    
    try:
        service = SymptomCheckerService()
        response = service.explain_condition(
            condition_name=data['condition_name'],
            detail_level=data['detail_level']
        )
        
        return Response(response)
        
    except Exception as e:
        return Response(
            {'error': {'type': 'service_error', 'message': str(e)}},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@login_required
@role_required(User.UserRole.ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT)
def symptom_checker_page(request):
    """Render the symptom checker frontend page."""
    return render(request, 'ai_services/symptom_checker.html')


@login_required
@role_required(User.UserRole.ADMIN, User.UserRole.DOCTOR)
def medical_reports_page(request):
    """Render the medical reports analyzer page."""
    return render(request, 'ai_services/medical_reports.html')


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def treatment_recommendation(request):
    """AI-powered treatment recommendations using OpenAI."""
    start_time = time.time()
    
    diagnosis = request.data.get('diagnosis', '')
    patient_id = request.data.get('patient_id')
    patient_context = request.data.get('patient_context', {})
    
    if not diagnosis:
        return Response(
            {'error': 'Diagnosis is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Load real patient data from database
    patient = get_patient_by_id(patient_id) if patient_id else None
    db_context = None
    if patient_id:
        from .services.patient_context import build_patient_context
        db_context = build_patient_context(patient_id)
        if db_context:
            patient_context = {**patient_context, **db_context}
    
    log = AIServiceLog.objects.create(
        service_type='treatment',
        user=request.user,
        patient=patient,
        request_data={
            'diagnosis': diagnosis,
            'patient_id': patient_id,
            'patient_context': patient_context,
        },
        status='processing'
    )
    
    try:
        # Initialize OpenAI client
        openai_client = OpenAIClient()
        
        # Build context string
        context_str = f"Diagnosis: {diagnosis}"
        if patient_context:
            context_str += f"\nPatient Context: {json.dumps(patient_context)}"
        
        system_prompt = """You are a medical AI assistant specializing in treatment recommendations.
Your task is to provide treatment options for a given diagnosis.

IMPORTANT GUIDELINES:
- Provide evidence-based treatment options when possible
- Include success rates and common side effects
- Suggest medications with typical dosages
- Recommend lifestyle changes
- Always include a disclaimer that this is AI-generated and should be verified by medical professionals
- Do not provide specific prescriptions - only general treatment options
- If the diagnosis is unclear or requires urgent care, recommend immediate medical consultation

Respond in JSON format with the following structure:
{
    "treatment_options": [
        {
            "treatment": "Treatment name",
            "description": "Description of the treatment",
            "success_rate": 0.85,
            "side_effects": ["side effect 1", "side effect 2"]
        }
    ],
    "medications": [
        {
            "name": "Medication name",
            "dosage": "Typical dosage range",
            "duration": "Typical duration",
            "purpose": "What it treats"
        }
    ],
    "lifestyle_recommendations": ["recommendation 1", "recommendation 2"],
    "follow_up_care": "Follow-up care instructions",
    "disclaimer": "AI-generated disclaimer"
}"""
        
        user_prompt = f"Provide treatment recommendations for: {context_str}"
        
        response = openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        if response['success'] and response['parsed_content']:
            response_data = response['parsed_content']
            
            log.response_data = response_data
            log.status = 'completed'
            log.processing_time_ms = processing_time
            log.model_used = response.get('model', settings.AI_MODEL)
            log.save()
            
            return Response({
                'success': True,
                'data': response_data,
                'processing_time_ms': processing_time,
                'model_used': response.get('model')
            })
        else:
            log.status = 'failed'
            log.error_message = response.get('error', 'Failed to generate treatment recommendations')
            log.save()
            
            return Response(
                {'error': response.get('error', 'Failed to generate treatment recommendations')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        log.status = 'failed'
        log.error_message = str(e)
        log.save()
        
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def risk_assessment(request):
    """AI-powered risk assessment using OpenAI."""
    start_time = time.time()
    
    patient_data = request.data.get('patient_data', {})
    assessment_type = request.data.get('assessment_type', 'general')
    patient_id = request.data.get('patient_id')
    
    # Merge real database patient records when patient_id is provided
    patient = get_patient_by_id(patient_id) if patient_id else None
    if patient_id:
        from .services.patient_context import build_patient_context
        db_context = build_patient_context(patient_id)
        if db_context:
            patient_data = {**patient_data, **db_context}
    
    if not patient_data:
        return Response(
            {'error': 'Patient data or patient_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    log = AIServiceLog.objects.create(
        service_type='risk_assessment',
        user=request.user,
        patient=patient,
        request_data={
            'patient_data': patient_data,
            'assessment_type': assessment_type,
            'patient_id': patient_id,
        },
        status='processing'
    )
    
    try:
        # Initialize OpenAI client
        openai_client = OpenAIClient()
        
        # Build context string
        context_str = f"Assessment Type: {assessment_type}\nPatient Data: {json.dumps(patient_data)}"
        
        system_prompt = """You are a medical AI assistant specializing in risk assessment.
Your task is to assess health risks based on patient data and assessment type.

IMPORTANT GUIDELINES:
- Provide evidence-based risk assessment
- Identify key risk factors based on the data provided
- Calculate an overall risk score (0.0 to 1.0)
- Categorize risk level (low, moderate, high, critical)
- Provide actionable recommendations
- Indicate if follow-up is required and urgency
- Always include a disclaimer that this is AI-generated and should be verified by medical professionals
- If data is insufficient, indicate what additional information is needed
- For critical risks, recommend immediate medical consultation

Respond in JSON format with the following structure:
{
    "risk_level": "low|moderate|high|critical",
    "risk_score": 0.65,
    "risk_factors": [
        {
            "factor": "Risk factor name",
            "severity": "low|moderate|high",
            "description": "Description of the risk factor"
        }
    ],
    "recommendations": ["recommendation 1", "recommendation 2"],
    "follow_up_required": true,
    "follow_up_urgency": "immediate|within_week|routine",
    "additional_tests_needed": ["test 1", "test 2"],
    "disclaimer": "AI-generated disclaimer"
}"""
        
        user_prompt = f"Perform risk assessment for: {context_str}"
        
        response = openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        if response['success'] and response['parsed_content']:
            response_data = response['parsed_content']
            
            log.response_data = response_data
            log.status = 'completed'
            log.processing_time_ms = processing_time
            log.model_used = response.get('model', settings.AI_MODEL)
            log.save()
            
            return Response({
                'success': True,
                'data': response_data,
                'processing_time_ms': processing_time,
                'model_used': response.get('model')
            })
        else:
            log.status = 'failed'
            log.error_message = response.get('error', 'Failed to generate risk assessment')
            log.save()
            
            return Response(
                {'error': response.get('error', 'Failed to generate risk assessment')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            
    except Exception as e:
        log.status = 'failed'
        log.error_message = str(e)
        log.save()
        
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class AIMedicalReportViewSet(viewsets.ModelViewSet):
    """ViewSet for managing AI medical reports."""
    serializer_class = AIMedicalReportSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['report_type', 'file_type', 'status', 'patient']
    search_fields = ['file_name']
    ordering_fields = ['created_at', 'updated_at']
    
    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user
        queryset = AIMedicalReport.objects.select_related('patient', 'uploaded_by').all()
        
        # If not admin/staff, filter by patient's associated reports
        if not user.is_staff and not user.is_superuser:
            # Filter by patient if user is a patient
            if hasattr(user, 'patient'):
                queryset = queryset.filter(patient=user.patient)
            # Otherwise show reports uploaded by the user
            else:
                queryset = queryset.filter(uploaded_by=user)
        
        return queryset
    
    @action(detail=False, methods=['post'], url_path='upload')
    def upload_report(self, request):
        """Upload a medical report for analysis."""
        serializer = AIMedicalReportUploadSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        data = serializer.validated_data
        uploaded_file = data['file']
        
        # Determine file type
        file_extension = uploaded_file.name.split('.')[-1].lower()
        file_type = 'pdf' if file_extension == 'pdf' else 'image'
        
        # Get patient
        from apps.patients.models import Patient
        try:
            patient = Patient.objects.get(id=data['patient_id'])
        except Patient.DoesNotExist:
            return Response(
                {'error': 'Patient not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create medical report record
        report = AIMedicalReport.objects.create(
            patient=patient,
            uploaded_by=request.user,
            report_type=data['report_type'],
            file_type=file_type,
            file=uploaded_file,
            file_name=uploaded_file.name,
            file_size=uploaded_file.size,
            status='uploaded'
        )
        
        # Trigger background processing
        from .tasks import process_ai_medical_report
        process_ai_medical_report.delay(report.id)
        
        return Response(
            {
                'message': 'Report uploaded successfully. Processing started.',
                'report_id': report.id,
                'status': report.status
            },
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['get'], url_path='analysis')
    def get_analysis(self, request, pk=None):
        """Get the analysis for a specific report."""
        report = self.get_object()
        
        try:
            analysis = report.analysis
            serializer = AIReportAnalysisDetailSerializer(analysis)
            return Response(serializer.data)
        except AIReportAnalysis.DoesNotExist:
            return Response(
                {'error': 'Analysis not available yet'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'], url_path='reanalyze')
    def reanalyze(self, request, pk=None):
        """Trigger re-analysis of a report."""
        report = self.get_object()
        
        if report.status == 'processing':
            return Response(
                {'error': 'Report is already being processed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Delete existing analysis if any
        AIReportAnalysis.objects.filter(report=report).delete()
        
        # Reset report status
        report.status = 'uploaded'
        report.error_message = ''
        report.save()
        
        # Trigger background processing
        from .tasks import process_ai_medical_report
        process_ai_medical_report.delay(report.id)
        
        return Response(
            {'message': 'Re-analysis started'},
            status=status.HTTP_202_ACCEPTED
        )


class AIReportAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing AI report analyses."""
    serializer_class = AIReportAnalysisDetailSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['report__report_type', 'report__status']
    ordering_fields = ['created_at', 'confidence_score']
    
    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user
        queryset = AIReportAnalysis.objects.select_related('report').all()
        
        # If not admin/staff, filter by patient's reports
        if not user.is_staff and not user.is_superuser:
            if hasattr(user, 'patient'):
                queryset = queryset.filter(report__patient=user.patient)
            else:
                queryset = queryset.filter(report__uploaded_by=user)
        
        return queryset


# Chatbot Views

@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
@ratelimit(key='ip', rate='20/hour', method='POST')
def chatbot_message(request):
    """
    Send a message to the healthcare chatbot.
    Public endpoint - no authentication required.
    """
    serializer = ChatbotMessageSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    data = serializer.validated_data
    message = data['message']
    session_id = data.get('session_id', '')
    
    # Get client IP for rate limiting
    ip_address = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    
    # Check rate limit
    chatbot_service = ChatbotService()
    is_allowed, error_message = chatbot_service.check_rate_limit(ip_address)
    
    if not is_allowed:
        return Response(
            {'error': error_message},
            status=status.HTTP_429_TOO_MANY_REQUESTS
        )
    
    # Moderate content
    is_safe, moderation_reason = chatbot_service.moderate_content(message)
    if not is_safe:
        return Response(
            {'error': 'Message contains inappropriate content', 'reason': moderation_reason},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Get or create session
        user_id = request.user.id if request.user.is_authenticated else None
        patient_id = request.user.patient.id if hasattr(request.user, 'patient') else None
        
        session = chatbot_service.get_or_create_session(
            session_id=session_id,
            user_id=user_id,
            patient_id=patient_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Generate response
        response_data = chatbot_service.generate_response(
            session=session,
            user_message=message,
            user_id=user_id
        )
        
        if response_data['success']:
            return Response({
                'success': True,
                'response': response_data['response'],
                'category': response_data['category'],
                'session_id': session.session_id,
                'tokens_used': response_data['tokens_used'],
                'processing_time_ms': response_data['processing_time_ms'],
                'knowledge_used': response_data['knowledge_used'],
                'fallback': response_data.get('fallback', False)
            })
        else:
            return Response(
                {'error': 'Failed to generate response'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class ChatSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing chat sessions (admin only)."""
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['status', 'user', 'patient']
    ordering_fields = ['started_at', 'last_activity', 'message_count']
    
    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user
        queryset = ChatSession.objects.select_related('user', 'patient').all()
        
        # Only admin/staff can view all sessions
        if not user.is_staff and not user.is_superuser:
            queryset = queryset.filter(user=user)
        
        return queryset
    
    @action(detail=True, methods=['post'], url_path='close')
    def close_session(self, request, pk=None):
        """Close a chat session."""
        session = self.get_object()
        chatbot_service = ChatbotService()
        success = chatbot_service.close_session(session.session_id)
        
        if success:
            return Response({'message': 'Session closed successfully'})
        else:
            return Response(
                {'error': 'Failed to close session'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['get'], url_path='stats')
    def session_stats(self, request, pk=None):
        """Get statistics for a session."""
        session = self.get_object()
        chatbot_service = ChatbotService()
        stats = chatbot_service.get_session_stats(session.session_id)
        return Response(stats)


class ChatMessageViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing chat messages (admin only)."""
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['session', 'role', 'category', 'is_flagged']
    ordering_fields = ['created_at']
    
    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user
        queryset = ChatMessage.objects.select_related('session').all()
        
        # Only admin/staff can view all messages
        if not user.is_staff and not user.is_superuser:
            queryset = queryset.filter(session__user=user)
        
        return queryset


class ChatbotKnowledgeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing chatbot knowledge base."""
    serializer_class = ChatbotKnowledgeSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['category', 'is_active', 'priority']
    search_fields = ['question', 'answer', 'keywords']
    ordering_fields = ['priority', 'usage_count', 'created_at']
    
    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user
        queryset = ChatbotKnowledge.objects.select_related('created_by').all()
        
        # Non-admin users can only view active entries
        if not user.is_staff and not user.is_superuser:
            queryset = queryset.filter(is_active=True)
        
        return queryset
    
    def perform_create(self, serializer):
        """Set created_by on create."""
        serializer.save(created_by=self.request.user)


class ChatbotFeedbackViewSet(viewsets.ModelViewSet):
    """ViewSet for managing chatbot feedback."""
    serializer_class = ChatbotFeedbackSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['message', 'rating', 'is_helpful']
    ordering_fields = ['created_at']
    
    def get_queryset(self):
        """Filter queryset based on user role."""
        user = self.request.user
        queryset = ChatbotFeedback.objects.select_related('message').all()
        
        # Only admin/staff can view all feedback
        if not user.is_staff and not user.is_superuser:
            # Users can only see feedback on their own messages
            queryset = queryset.filter(message__session__user=user)
        
        return queryset


@login_required
@role_required(User.UserRole.ADMIN, User.UserRole.DOCTOR, User.UserRole.PATIENT)
def chatbot_page(request):
    """Render the chatbot frontend page."""
    return render(request, 'ai_services/chatbot.html')
