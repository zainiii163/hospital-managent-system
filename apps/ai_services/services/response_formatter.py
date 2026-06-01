"""
Response formatting utilities for AI services.
"""
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Formats AI responses for consistent API output."""
    
    def format_symptom_analysis(
        self,
        ai_content: Optional[Dict[str, Any]],
        usage: Dict[str, int],
        model: str
    ) -> Dict[str, Any]:
        """
        Format symptom analysis response.
        
        Args:
            ai_content: Parsed AI response content
            usage: Token usage information
            model: Model used for generation
            
        Returns:
            Formatted response dictionary
        """
        if not ai_content:
            return self.format_error_response(
                error_type='empty_response',
                message='AI returned empty response'
            )
        
        # Extract and validate urgency level
        urgency_level = ai_content.get('urgency_level', 'medium').lower()
        valid_urgency = ['low', 'medium', 'high', 'emergency']
        if urgency_level not in valid_urgency:
            urgency_level = 'medium'
        
        # Format possible conditions
        conditions = ai_content.get('possible_conditions', [])
        formatted_conditions = []
        for condition in conditions[:5]:  # Limit to 5 conditions
            formatted_conditions.append({
                'name': condition.get('name', 'Unknown'),
                'probability': condition.get('probability', 'low'),
                'description': condition.get('description', ''),
                'common_symptoms': condition.get('common_symptoms', []),
                'urgency': condition.get('urgency', 'medium')
            })
        
        # Build response
        response = {
            'success': True,
            'data': {
                'possible_conditions': formatted_conditions,
                'recommended_departments': ai_content.get('recommended_departments', []),
                'urgency_level': urgency_level,
                'urgency_description': self._get_urgency_description(urgency_level),
                'home_care_suggestions': ai_content.get('home_care_suggestions', []),
                'warning_signs': ai_content.get('warning_signs', []),
                'follow_up_questions': ai_content.get('follow_up_questions', []),
                'disclaimer': self._ensure_disclaimer(ai_content.get('disclaimer'))
            },
            'metadata': {
                'model': model,
                'tokens_used': usage.get('total_tokens', 0),
                'processing_time': datetime.utcnow().isoformat(),
                'response_version': '1.0'
            }
        }
        
        return response
    
    def format_error_response(
        self,
        error_type: str,
        message: str,
        details: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Format error response.
        
        Args:
            error_type: Type of error
            message: Error message
            details: Additional error details
            
        Returns:
            Formatted error response
        """
        response = {
            'success': False,
            'error': {
                'type': error_type,
                'message': message,
                'timestamp': datetime.utcnow().isoformat()
            }
        }
        
        if details:
            response['error']['details'] = details
        
        return response
    
    def format_conversation_message(
        self,
        role: str,
        content: str,
        timestamp: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Format a single conversation message.
        
        Args:
            role: 'user' or 'assistant'
            content: Message content
            timestamp: Optional timestamp
            
        Returns:
            Formatted message dictionary
        """
        return {
            'role': role,
            'content': content,
            'timestamp': timestamp or datetime.utcnow().isoformat()
        }
    
    def format_follow_up_response(
        self,
        questions: List[Dict[str, str]],
        reasoning: str
    ) -> Dict[str, Any]:
        """
        Format follow-up questions response.
        
        Args:
            questions: List of question dictionaries
            reasoning: Reasoning for question selection
            
        Returns:
            Formatted response
        """
        return {
            'success': True,
            'data': {
                'questions': questions,
                'reasoning': reasoning,
                'total_questions': len(questions)
            }
        }
    
    def format_condition_explanation(
        self,
        condition_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Format condition explanation response.
        
        Args:
            condition_data: Condition information from AI
            
        Returns:
            Formatted response
        """
        return {
            'success': True,
            'data': {
                'name': condition_data.get('name', ''),
                'description': condition_data.get('description', ''),
                'common_symptoms': condition_data.get('common_symptoms', []),
                'possible_causes': condition_data.get('possible_causes', []),
                'general_treatment': condition_data.get('general_treatment', []),
                'when_to_see_doctor': condition_data.get('when_to_see_doctor', []),
                'prevention_tips': condition_data.get('prevention_tips', []),
                'disclaimer': self._ensure_disclaimer(condition_data.get('disclaimer'))
            }
        }
    
    def _get_urgency_description(self, urgency_level: str) -> str:
        """Get human-readable urgency description."""
        descriptions = {
            'low': 'Your symptoms appear to be non-urgent. You may schedule a routine appointment.',
            'medium': 'Your symptoms require medical attention within the next few days. Please schedule an appointment soon.',
            'high': 'Your symptoms require prompt medical attention. Please seek care within 24 hours.',
            'emergency': 'This appears to be a medical emergency. Please call emergency services immediately or go to the nearest emergency room.'
        }
        return descriptions.get(urgency_level, descriptions['medium'])
    
    def _ensure_disclaimer(self, disclaimer: Optional[str]) -> str:
        """Ensure proper medical disclaimer is present."""
        standard_disclaimer = (
            "This AI-powered symptom checker is for informational purposes only and is not a substitute "
            "for professional medical advice, diagnosis, or treatment. Always seek the advice of your "
            "physician or other qualified health provider with any questions you may have regarding a "
            "medical condition. If you think you may have a medical emergency, call your doctor or "
            "emergency services immediately."
        )
        
        if disclaimer and 'medical advice' in disclaimer.lower():
            return disclaimer
        
        return standard_disclaimer
    
    def format_chat_response(
        self,
        message: str,
        is_user: bool,
        timestamp: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Format response for chat interface.
        
        Args:
            message: Message content
            is_user: Whether this is a user message
            timestamp: Optional timestamp
            metadata: Optional metadata
            
        Returns:
            Formatted chat message
        """
        return {
            'id': f"msg_{datetime.utcnow().timestamp()}",
            'role': 'user' if is_user else 'assistant',
            'content': message,
            'timestamp': timestamp or datetime.utcnow().isoformat(),
            'metadata': metadata or {}
        }
    
    def truncate_content(self, content: str, max_length: int = 500) -> str:
        """
        Truncate content to maximum length with ellipsis.
        
        Args:
            content: Content to truncate
            max_length: Maximum length
            
        Returns:
            Truncated content
        """
        if len(content) <= max_length:
            return content
        
        return content[:max_length - 3] + '...'
