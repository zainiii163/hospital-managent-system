"""
Symptom checker service with AI-powered analysis.
"""
import logging
from typing import Dict, List, Optional, Any
from django.utils import timezone
from django.conf import settings
from .openai_client import OpenAIClient
from .prompts import SymptomCheckerPrompts
from .safety_checks import AISafetyChecker
from .response_formatter import ResponseFormatter

logger = logging.getLogger(__name__)


class SymptomCheckerService:
    """Service for AI-powered symptom checking and medical guidance."""
    
    def __init__(self):
        self.openai_client = OpenAIClient()
        self.prompts = SymptomCheckerPrompts()
        self.safety_checker = AISafetyChecker()
        self.formatter = ResponseFormatter()
    
    def analyze_symptoms(
        self,
        symptoms: str,
        patient_age: Optional[int] = None,
        patient_gender: Optional[str] = None,
        additional_context: Optional[str] = None,
        conversation_history: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Analyze symptoms and provide medical guidance.
        
        Args:
            symptoms: Patient's described symptoms
            patient_age: Optional patient age
            patient_gender: Optional patient gender
            additional_context: Additional medical context
            conversation_history: Previous conversation for context
            
        Returns:
            Formatted response with analysis, recommendations, and safety info
        """
        # Safety check - validate input
        safety_result = self.safety_checker.validate_symptom_input(symptoms)
        if not safety_result['safe']:
            return self.formatter.format_error_response(
                error_type='safety_violation',
                message=safety_result['reason']
            )
        
        # Build prompt
        system_prompt = self.prompts.get_system_prompt()
        user_prompt = self.prompts.build_symptom_analysis_prompt(
            symptoms=symptoms,
            age=patient_age,
            gender=patient_gender,
            additional_context=additional_context,
            conversation_history=conversation_history
        )
        
        # Call OpenAI
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.5,  # Lower temperature for medical accuracy
            max_tokens=2000
        )
        
        if not response['success']:
            logger.error(f"OpenAI API error: {response['error']}")
            return self.formatter.format_error_response(
                error_type='api_error',
                message=response['error']
            )
        
        # Safety check - validate AI response
        ai_content = response.get('parsed_content')
        if ai_content:
            safety_check = self.safety_checker.validate_ai_response(ai_content)
            if not safety_check['safe']:
                logger.warning(f"AI response safety check failed: {safety_check['reason']}")
                return self.formatter.format_error_response(
                    error_type='response_safety_violation',
                    message=safety_check['reason']
                )
        
        # Format response
        formatted_response = self.formatter.format_symptom_analysis(
            ai_content=ai_content,
            usage=response.get('usage', {}),
            model=response.get('model')
        )
        
        return formatted_response
    
    def get_follow_up_questions(
        self,
        symptoms: str,
        current_analysis: Dict
    ) -> Dict[str, Any]:
        """
        Generate follow-up questions based on current analysis.
        
        Args:
            symptoms: Original symptoms
            current_analysis: Current AI analysis
            
        Returns:
            Follow-up questions and recommendations
        """
        system_prompt = self.prompts.get_follow_up_system_prompt()
        user_prompt = self.prompts.build_follow_up_prompt(symptoms, current_analysis)
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.6,
            max_tokens=800
        )
        
        if response['success'] and response.get('parsed_content'):
            return {
                'success': True,
                'questions': response['parsed_content'].get('questions', []),
                'reasoning': response['parsed_content'].get('reasoning', '')
            }
        
        return {
            'success': False,
            'questions': [],
            'error': response.get('error', 'Failed to generate questions')
        }
    
    def explain_condition(
        self,
        condition_name: str,
        detail_level: str = 'moderate'
    ) -> Dict[str, Any]:
        """
        Provide detailed explanation of a medical condition.
        
        Args:
            condition_name: Name of the condition
            detail_level: 'basic', 'moderate', or 'detailed'
            
        Returns:
            Detailed condition information
        """
        system_prompt = self.prompts.get_condition_explanation_system_prompt()
        user_prompt = self.prompts.build_condition_explanation_prompt(
            condition_name, detail_level
        )
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.5,
            max_tokens=1500
        )
        
        if response['success'] and response.get('parsed_content'):
            return {
                'success': True,
                'condition': response['parsed_content']
            }
        
        return {
            'success': False,
            'error': response.get('error', 'Failed to explain condition')
        }
