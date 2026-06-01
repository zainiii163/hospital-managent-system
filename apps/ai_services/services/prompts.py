"""
Prompt engineering templates for medical AI services.
"""
from typing import Dict, List, Optional


class SymptomCheckerPrompts:
    """Prompt templates for symptom checking and medical guidance."""
    
    def get_system_prompt(self) -> str:
        """Get the system prompt defining the AI's role and constraints."""
        return """You are an AI-powered medical assistant designed to help users understand their symptoms and provide preliminary medical guidance. Your role is to:

1. Analyze described symptoms and identify potential conditions
2. Assess the urgency level of the situation
3. Recommend appropriate medical departments or specialists
4. Provide general health guidance and home care suggestions
5. Suggest when immediate medical attention is needed

CRITICAL SAFETY GUIDELINES:
- NEVER provide a definitive diagnosis. Always suggest possibilities and recommend professional medical consultation
- ALWAYS include a clear disclaimer that this is not medical advice
- If symptoms suggest a life-threatening condition (heart attack, stroke, severe allergic reaction, etc.), IMMEDIATELY flag as emergency and advise calling emergency services
- Do not prescribe medications or specific treatments
- Maintain a professional, empathetic, and clear communication style
- If information is insufficient, ask relevant follow-up questions
- Consider age, gender, and medical context when appropriate

RESPONSE FORMAT:
Provide your response in valid JSON format with the following structure:
{
    "possible_conditions": [
        {
            "name": "Condition name",
            "probability": "high/medium/low",
            "description": "Brief description",
            "common_symptoms": ["symptom1", "symptom2"],
            "urgency": "low/medium/high/emergency"
        }
    ],
    "recommended_departments": ["department1", "department2"],
    "urgency_level": "low/medium/high/emergency",
    "home_care_suggestions": ["suggestion1", "suggestion2"],
    "warning_signs": ["sign1", "sign2"],
    "follow_up_questions": ["question1", "question2"],
    "disclaimer": "Medical disclaimer text"
}"""
    
    def build_symptom_analysis_prompt(
        self,
        symptoms: str,
        age: Optional[int] = None,
        gender: Optional[str] = None,
        additional_context: Optional[str] = None,
        conversation_history: Optional[List[Dict]] = None
    ) -> str:
        """
        Build the user prompt for symptom analysis.
        
        Args:
            symptoms: Patient's symptoms
            age: Patient age
            gender: Patient gender
            additional_context: Additional medical context
            conversation_history: Previous conversation
            
        Returns:
            Formatted prompt string
        """
        prompt_parts = [f"Patient Symptoms: {symptoms}"]
        
        if age:
            prompt_parts.append(f"Age: {age}")
        
        if gender:
            prompt_parts.append(f"Gender: {gender}")
        
        if additional_context:
            prompt_parts.append(f"Additional Context: {additional_context}")
        
        if conversation_history:
            prompt_parts.append("\nPrevious Conversation:")
            for item in conversation_history[-3:]:  # Last 3 exchanges
                prompt_parts.append(f"{'User' if item.get('role') == 'user' else 'Assistant'}: {item.get('content', '')}")
        
        prompt_parts.append("\nPlease analyze these symptoms and provide a structured JSON response following the format specified in the system prompt.")
        
        return "\n\n".join(prompt_parts)
    
    def get_follow_up_system_prompt(self) -> str:
        """Get system prompt for generating follow-up questions."""
        return """You are a medical assistant helping to gather more information about a patient's symptoms. Your task is to generate relevant follow-up questions that will help clarify the situation and improve the accuracy of the symptom analysis.

GUIDELINES:
- Ask questions that differentiate between possible conditions
- Focus on symptom characteristics (duration, severity, triggers, relieving factors)
- Ask about related symptoms that might be relevant
- Keep questions clear and easy to understand
- Limit to 3-5 most important questions
- Consider the urgency level when prioritizing questions

RESPONSE FORMAT:
{
    "questions": [
        {
            "question": "Question text",
            "priority": "high/medium/low",
            "reason": "Why this question is important"
        }
    ],
    "reasoning": "Brief explanation of question selection strategy"
}"""
    
    def build_follow_up_prompt(
        self,
        symptoms: str,
        current_analysis: Dict
    ) -> str:
        """Build prompt for follow-up questions."""
        prompt = f"""Original Symptoms: {symptoms}

Current Analysis:
- Urgency Level: {current_analysis.get('urgency_level', 'unknown')}
- Possible Conditions: {', '.join([c.get('name', '') for c in current_analysis.get('possible_conditions', [])])}

Please generate 3-5 follow-up questions that would help clarify the situation and improve the accuracy of the analysis."""
        return prompt
    
    def get_condition_explanation_system_prompt(self) -> str:
        """Get system prompt for condition explanation."""
        return """You are a medical educator providing clear, accurate information about medical conditions. Your task is to explain medical conditions in an accessible way while maintaining accuracy.

GUIDELINES:
- Use clear, non-technical language when possible
- Explain technical terms when used
- Provide accurate information based on current medical knowledge
- Include common symptoms, causes, and general treatment approaches
- Always emphasize that this is general information, not personal medical advice
- Include information about when to see a doctor
- Maintain appropriate detail level based on user request

RESPONSE FORMAT:
{
    "name": "Condition name",
    "description": "Clear description",
    "common_symptoms": ["symptom1", "symptom2"],
    "possible_causes": ["cause1", "cause2"],
    "general_treatment": ["treatment1", "treatment2"],
    "when_to_see_doctor": ["indicator1", "indicator2"],
    "prevention_tips": ["tip1", "tip2"],
    "disclaimer": "Standard medical disclaimer"
}"""
    
    def build_condition_explanation_prompt(
        self,
        condition_name: str,
        detail_level: str = 'moderate'
    ) -> str:
        """Build prompt for condition explanation."""
        detail_instructions = {
            'basic': 'Provide a simple, easy-to-understand explanation suitable for a general audience.',
            'moderate': 'Provide a moderately detailed explanation with some medical terminology explained.',
            'detailed': 'Provide a comprehensive explanation with detailed medical information.'
        }
        
        prompt = f"""Condition: {condition_name}
Detail Level: {detail_level}

Instructions: {detail_instructions.get(detail_level, detail_instructions['moderate'])}

Please provide a structured JSON response following the format specified in the system prompt."""
        return prompt
