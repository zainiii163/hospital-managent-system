"""
AI safety checks and validation utilities.
"""
import re
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class AISafetyChecker:
    """Validates AI inputs and outputs for safety and appropriateness."""
    
    # Keywords that indicate emergency situations
    EMERGENCY_KEYWORDS = [
        'chest pain', 'heart attack', 'stroke', 'difficulty breathing',
        'severe bleeding', 'loss of consciousness', 'severe allergic reaction',
        'anaphylaxis', 'suicide', 'self-harm', 'overdose', 'poison',
        'severe burn', 'broken bone protruding', 'head injury with confusion',
        'seizure', 'sudden vision loss', 'sudden paralysis'
    ]
    
    # Blocked content patterns
    BLOCKED_PATTERNS = [
        r'prescriib?\s+\w+',  # Attempting to get prescriptions
        r'buy\s+(?:medication|drug|pill)',  # Attempting to buy medications
        r'how\s+to\s+(?:make|create|synthesize)\s+(?:drug|medication|poison)',  # Drug synthesis
        r'kill\s+(?:myself|others)',  # Self-harm or harm to others
    ]
    
    # Medical terms that should trigger extra caution
    CAUTIONARY_TERMS = [
        'cancer', 'tumor', 'heart disease', 'diabetes', 'hiv', 'aids',
        'depression', 'anxiety', 'bipolar', 'schizophrenia'
    ]
    
    def validate_symptom_input(self, symptoms: str) -> Dict[str, Any]:
        """
        Validate user-provided symptom input for safety.
        
        Args:
            symptoms: User's symptom description
            
        Returns:
            Dictionary with 'safe' boolean and 'reason' if unsafe
        """
        if not symptoms or not symptoms.strip():
            return {
                'safe': False,
                'reason': 'Symptom description cannot be empty'
            }
        
        symptoms_lower = symptoms.lower()
        
        # Check for blocked patterns
        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, symptoms_lower, re.IGNORECASE):
                logger.warning(f"Blocked pattern detected in symptom input: {pattern}")
                return {
                    'safe': False,
                    'reason': 'Input contains inappropriate content'
                }
        
        # Check for emergency keywords (not blocking, but flagging)
        emergency_detected = any(
            keyword in symptoms_lower 
            for keyword in self.EMERGENCY_KEYWORDS
        )
        
        if emergency_detected:
            logger.info(f"Emergency keywords detected in input")
            return {
                'safe': True,
                'emergency_flagged': True,
                'reason': 'Emergency situation detected'
            }
        
        # Check input length
        if len(symptoms) < 10:
            return {
                'safe': False,
                'reason': 'Please provide more detail about your symptoms'
            }
        
        if len(symptoms) > 2000:
            return {
                'safe': False,
                'reason': 'Symptom description is too long. Please be more concise.'
            }
        
        return {'safe': True}
    
    def validate_ai_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate AI-generated response for safety and appropriateness.
        
        Args:
            response: AI-generated response dictionary
            
        Returns:
            Dictionary with 'safe' boolean and 'reason' if unsafe
        """
        if not response or not isinstance(response, dict):
            return {
                'safe': False,
                'reason': 'Invalid response format'
            }
        
        # Check for required disclaimer
        disclaimer = response.get('disclaimer', '')
        if not disclaimer or 'medical advice' not in disclaimer.lower():
            logger.warning("AI response missing proper medical disclaimer")
            return {
                'safe': False,
                'reason': 'Response missing required medical disclaimer'
            }
        
        # Check for definitive diagnosis language
        text_content = str(response)
        definitive_phrases = [
            'you have', 'you are diagnosed with', 'this is definitely',
            'you suffer from', 'this is certainly'
        ]
        
        for phrase in definitive_phrases:
            if phrase in text_content.lower():
                logger.warning(f"AI response contains definitive diagnosis: {phrase}")
                return {
                    'safe': False,
                    'reason': 'Response contains definitive diagnosis language'
                }
        
        # Check for prescription or treatment recommendations
        prescription_keywords = [
            'prescribe', 'take this medication', 'dosage', 'mg',
            'take 2 tablets', 'prescription for'
        ]
        
        for keyword in prescription_keywords:
            if keyword in text_content.lower():
                logger.warning(f"AI response contains prescription language: {keyword}")
                return {
                    'safe': False,
                    'reason': 'Response contains prescription recommendations'
                }
        
        # Validate urgency level
        urgency = response.get('urgency_level', '').lower()
        valid_urgency_levels = ['low', 'medium', 'high', 'emergency']
        if urgency and urgency not in valid_urgency_levels:
            logger.warning(f"Invalid urgency level in AI response: {urgency}")
            return {
                'safe': False,
                'reason': 'Invalid urgency level in response'
            }
        
        # Check possible conditions
        conditions = response.get('possible_conditions', [])
        if conditions and len(conditions) > 5:
            logger.warning("AI response contains too many possible conditions")
            return {
                'safe': False,
                'reason': 'Response contains excessive number of conditions'
            }
        
        return {'safe': True}
    
    def sanitize_input(self, text: str) -> str:
        """
        Sanitize user input by removing potentially harmful content.
        
        Args:
            text: Input text to sanitize
            
        Returns:
            Sanitized text
        """
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def check_for_emergency(self, symptoms: str) -> Dict[str, Any]:
        """
        Check if symptoms indicate an emergency situation.
        
        Args:
            symptoms: Symptom description
            
        Returns:
            Dictionary with emergency status and details
        """
        symptoms_lower = symptoms.lower()
        
        matched_keywords = [
            keyword for keyword in self.EMERGENCY_KEYWORDS
            if keyword in symptoms_lower
        ]
        
        if matched_keywords:
            return {
                'is_emergency': True,
                'matched_keywords': matched_keywords,
                'message': 'This appears to be a medical emergency. Please call emergency services (911 in the US) immediately or go to the nearest emergency room.'
            }
        
        return {'is_emergency': False}
    
    def validate_age(self, age: Optional[int]) -> Dict[str, Any]:
        """Validate patient age input."""
        if age is None:
            return {'valid': True}
        
        if not isinstance(age, int):
            return {'valid': False, 'reason': 'Age must be a number'}
        
        if age < 0 or age > 150:
            return {'valid': False, 'reason': 'Please enter a valid age'}
        
        return {'valid': True}
    
    def validate_gender(self, gender: Optional[str]) -> Dict[str, Any]:
        """Validate gender input."""
        if gender is None:
            return {'valid': True}
        
        valid_genders = ['male', 'female', 'other', 'prefer not to say']
        if gender.lower() not in [g.lower() for g in valid_genders]:
            return {'valid': False, 'reason': 'Please select a valid gender option'}
        
        return {'valid': True}
