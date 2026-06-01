"""
AI Healthcare Chatbot Service.
Provides intelligent conversational AI for hospital website with context awareness.
"""
import uuid
import logging
import time
from typing import Dict, List, Optional, Any, Tuple
from django.conf import settings
from django.utils import timezone
from django.core.cache import cache
from django.db.models import Q, F

from .openai_client import OpenAIClient
from ..models import ChatSession, ChatMessage, ChatbotKnowledge

logger = logging.getLogger(__name__)


class ChatbotService:
    """Healthcare chatbot service with OpenAI integration and knowledge base."""
    
    # System prompts for different contexts
    SYSTEM_PROMPT = """You are a helpful AI healthcare assistant for a hospital. Your role is to:

1. Provide general health information and guidance
2. Help with appointment scheduling and inquiries
3. Answer frequently asked questions about hospital services
4. Provide medication information (general usage, not prescriptions)
5. Assist patients with hospital navigation and policies
6. Offer empathetic support and direct to appropriate services

IMPORTANT GUIDELINES:
- Always include a disclaimer that you are an AI, not a doctor
- Never provide specific medical diagnoses or treatment plans
- For emergencies, always direct users to call emergency services (911)
- Recommend consulting healthcare professionals for specific medical concerns
- Be compassionate, clear, and professional in all responses
- If unsure, admit it and suggest contacting the hospital directly
- Keep responses concise (2-3 paragraphs maximum)
- Use simple, patient-friendly language

HOSPITAL CONTEXT:
- This is a modern hospital with comprehensive medical services
- Services include: emergency care, diagnostics, surgeries, pharmacy, laboratory
- Operating hours: 24/7 emergency, 8AM-8PM for outpatient services
- Appointment booking available online and by phone"""

    RATE_LIMIT_KEY = "chatbot_rate_limit_{ip}"
    RATE_LIMIT_REQUESTS = 20  # requests per hour
    RATE_LIMIT_WINDOW = 3600  # 1 hour in seconds
    
    def __init__(self):
        """Initialize chatbot service."""
        self.openai_client = OpenAIClient()
    
    def check_rate_limit(self, ip_address: str) -> Tuple[bool, str]:
        """
        Check if IP address is within rate limits.
        
        Args:
            ip_address: Client IP address
            
        Returns:
            Tuple of (is_allowed, error_message)
        """
        cache_key = self.RATE_LIMIT_KEY.format(ip=ip_address)
        request_count = cache.get(cache_key, 0)
        
        if request_count >= self.RATE_LIMIT_REQUESTS:
            return False, f"Rate limit exceeded. Maximum {self.RATE_LIMIT_REQUESTS} requests per hour."
        
        # Increment counter
        cache.set(cache_key, request_count + 1, self.RATE_LIMIT_WINDOW)
        return True, ""
    
    def create_session(
        self,
        user_id: Optional[int] = None,
        patient_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> ChatSession:
        """
        Create a new chat session.
        
        Args:
            user_id: Optional user ID
            patient_id: Optional patient ID
            ip_address: Client IP address
            user_agent: Client user agent string
            
        Returns:
            ChatSession instance
        """
        session_id = str(uuid.uuid4())
        
        session = ChatSession.objects.create(
            session_id=session_id,
            user_id=user_id,
            patient_id=patient_id,
            ip_address=ip_address,
            user_agent=user_agent,
            status='active'
        )
        
        logger.info(f"Created new chat session: {session_id}")
        return session
    
    def get_or_create_session(
        self,
        session_id: Optional[str] = None,
        user_id: Optional[int] = None,
        patient_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> ChatSession:
        """
        Get existing session or create new one.
        
        Args:
            session_id: Existing session ID
            user_id: Optional user ID
            patient_id: Optional patient ID
            ip_address: Client IP address
            user_agent: Client user agent string
            
        Returns:
            ChatSession instance
        """
        if session_id:
            try:
                session = ChatSession.objects.get(session_id=session_id, status='active')
                session.last_activity = timezone.now()
                session.save(update_fields=['last_activity'])
                return session
            except ChatSession.DoesNotExist:
                pass
        
        return self.create_session(user_id, patient_id, ip_address, user_agent)
    
    def get_conversation_history(self, session: ChatSession, limit: int = 10) -> List[Dict[str, str]]:
        """
        Get conversation history for context.
        
        Args:
            session: ChatSession instance
            limit: Maximum number of messages to retrieve
            
        Returns:
            List of message dictionaries with role and content
        """
        messages = session.messages.order_by('created_at')[:limit]
        
        history = []
        for msg in messages:
            history.append({
                'role': msg.role,
                'content': msg.content
            })
        
        return history
    
    def search_knowledge_base(self, query: str, category: Optional[str] = None) -> List[ChatbotKnowledge]:
        """
        Search knowledge base for relevant answers.
        
        Args:
            query: Search query
            category: Optional category filter
            
        Returns:
            List of matching ChatbotKnowledge entries
        """
        queryset = ChatbotKnowledge.objects.filter(is_active=True)
        
        if category:
            queryset = queryset.filter(category=category)
        
        # Search in question, answer, and keywords
        search_terms = query.lower().split()
        q_objects = Q()
        
        for term in search_terms:
            q_objects |= Q(question__icontains=term)
            q_objects |= Q(answer__icontains=term)
            q_objects |= Q(keywords__icontains=term)
        
        results = queryset.filter(q_objects).order_by('-priority', '-usage_count')[:5]
        
        # Update usage count for found results
        for result in results:
            result.increment_usage()
        
        return results
    
    def moderate_content(self, content: str) -> Tuple[bool, str]:
        """
        Moderate content for inappropriate material.
        
        Args:
            content: Content to moderate
            
        Returns:
            Tuple of (is_safe, reason)
        """
        # Basic moderation rules
        prohibited_patterns = [
            'harm', 'kill', 'suicide', 'self-harm',
            'illegal', 'drug abuse', 'violence'
        ]
        
        content_lower = content.lower()
        
        for pattern in prohibited_patterns:
            if pattern in content_lower:
                return False, f"Content contains prohibited term: {pattern}"
        
        return True, ""
    
    def classify_message(self, content: str) -> str:
        """
        Classify message into category.
        
        Args:
            content: Message content
            
        Returns:
            Category string
        """
        content_lower = content.lower()
        
        category_keywords = {
            'appointment': ['appointment', 'schedule', 'book', 'reschedule', 'cancel appointment'],
            'medicine': ['medicine', 'medication', 'drug', 'prescription', 'pharmacy', 'dosage'],
            'hospital_info': ['hospital', 'location', 'hours', 'contact', 'phone', 'address'],
            'faq': ['faq', 'question', 'how to', 'what is', 'where is'],
            'patient_assistance': ['help', 'assist', 'support', 'patient portal', 'records'],
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in content_lower for keyword in keywords):
                return category
        
        return 'general'
    
    def generate_response(
        self,
        session: ChatSession,
        user_message: str,
        user_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate AI response to user message.
        
        Args:
            session: ChatSession instance
            user_message: User's message
            user_id: Optional user ID
            
        Returns:
            Response dictionary with answer and metadata
        """
        start_time = time.time()
        
        # Classify message
        category = self.classify_message(user_message)
        
        # Search knowledge base first
        knowledge_results = self.search_knowledge_base(user_message, category)
        
        context_messages = []
        knowledge_context = ""
        
        if knowledge_results:
            # Use knowledge base results as context
            knowledge_context = "\n\n".join([
                f"Q: {kb.question}\nA: {kb.answer}"
                for kb in knowledge_results
            ])
            context_messages.append({
                'role': 'system',
                'content': f"{self.SYSTEM_PROMPT}\n\nRELEVANT KNOWLEDGE BASE:\n{knowledge_context}"
            })
        else:
            context_messages.append({
                'role': 'system',
                'content': self.SYSTEM_PROMPT
            })
        
        # Add conversation history
        history = self.get_conversation_history(session)
        context_messages.extend(history)
        
        # Add current user message
        context_messages.append({
            'role': 'user',
            'content': user_message
        })
        
        # Generate AI response
        response = self.openai_client.chat_completion(
            messages=context_messages,
            temperature=0.7,
            max_tokens=800
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        if response['success']:
            # Save user message
            ChatMessage.objects.create(
                session=session,
                role='user',
                content=user_message,
                category=category
            )
            
            # Save assistant response
            ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=response['content'],
                category=category,
                tokens_used=response['usage'].get('total_tokens'),
                processing_time_ms=processing_time
            )
            
            session.increment_message_count()
            
            return {
                'success': True,
                'response': response['content'],
                'category': category,
                'tokens_used': response['usage'].get('total_tokens'),
                'processing_time_ms': processing_time,
                'knowledge_used': len(knowledge_results) > 0
            }
        else:
            logger.error(f"Failed to generate response: {response.get('error')}")
            
            # Fallback response
            fallback_response = self._get_fallback_response(user_message, knowledge_results)
            
            ChatMessage.objects.create(
                session=session,
                role='user',
                content=user_message,
                category=category
            )
            
            ChatMessage.objects.create(
                session=session,
                role='assistant',
                content=fallback_response,
                category=category,
                processing_time_ms=processing_time
            )
            
            session.increment_message_count()
            
            return {
                'success': True,
                'response': fallback_response,
                'category': category,
                'tokens_used': 0,
                'processing_time_ms': processing_time,
                'knowledge_used': len(knowledge_results) > 0,
                'fallback': True
            }
    
    def _get_fallback_response(self, query: str, knowledge_results: List[ChatbotKnowledge]) -> str:
        """
        Get fallback response when AI fails.
        
        Args:
            query: User query
            knowledge_results: Knowledge base results
            
        Returns:
            Fallback response string
        """
        if knowledge_results:
            return knowledge_results[0].answer
        
        return """I apologize, but I'm having trouble processing your request right now. 
        
For immediate assistance, please:
- Call our main reception at [Hospital Phone Number]
- Email us at support@hospital.com
- Visit our hospital in person

Our team is available to help you with any questions or concerns you may have."""
    
    def close_session(self, session_id: str) -> bool:
        """
        Close a chat session.
        
        Args:
            session_id: Session ID to close
            
        Returns:
            True if successful
        """
        try:
            session = ChatSession.objects.get(session_id=session_id)
            session.status = 'closed'
            session.ended_at = timezone.now()
            session.save(update_fields=['status', 'ended_at'])
            logger.info(f"Closed chat session: {session_id}")
            return True
        except ChatSession.DoesNotExist:
            logger.warning(f"Session not found: {session_id}")
            return False
    
    def get_session_stats(self, session_id: str) -> Dict[str, Any]:
        """
        Get statistics for a session.
        
        Args:
            session_id: Session ID
            
        Returns:
            Statistics dictionary
        """
        try:
            session = ChatSession.objects.get(session_id=session_id)
            messages = session.messages.all()
            
            return {
                'session_id': session.session_id,
                'status': session.status,
                'message_count': session.message_count,
                'duration_minutes': int((timezone.now() - session.started_at).total_seconds() / 60),
                'total_tokens': sum(m.tokens_used or 0 for m in messages),
                'categories': list(messages.values_list('category', flat=True).distinct())
            }
        except ChatSession.DoesNotExist:
            return {}
