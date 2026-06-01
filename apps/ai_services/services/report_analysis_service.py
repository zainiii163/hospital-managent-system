"""
AI service for analyzing medical reports and providing patient-friendly explanations.
"""
import logging
import json
from typing import Dict, Any, List
from .openai_client import OpenAIClient

logger = logging.getLogger(__name__)


class ReportAnalysisService:
    """Service for AI-powered medical report analysis."""
    
    def __init__(self, openai_client: OpenAIClient = None):
        """
        Initialize report analysis service.
        
        Args:
            openai_client: OpenAI client instance (creates new if not provided)
        """
        self.openai_client = openai_client or OpenAIClient()
    
    def analyze_report(self, extracted_text: str, report_type: str) -> Dict[str, Any]:
        """
        Analyze extracted medical report text using AI.
        
        Args:
            extracted_text: Text extracted from the medical report
            report_type: Type of report (lab_report, prescription, etc.)
            
        Returns:
            Dictionary with analysis results
        """
        try:
            # Generate analysis based on report type
            if report_type == 'lab_report':
                analysis = self._analyze_lab_report(extracted_text)
            elif report_type == 'prescription':
                analysis = self._analyze_prescription(extracted_text)
            elif report_type == 'radiology':
                analysis = self._analyze_radiology_report(extracted_text)
            elif report_type == 'pathology':
                analysis = self._analyze_pathology_report(extracted_text)
            elif report_type == 'discharge_summary':
                analysis = self._analyze_discharge_summary(extracted_text)
            else:
                analysis = self._analyze_generic_report(extracted_text)
            
            return {
                'success': True,
                **analysis
            }
            
        except Exception as e:
            logger.error(f"Report analysis failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _analyze_lab_report(self, text: str) -> Dict[str, Any]:
        """Analyze laboratory report."""
        system_prompt = """You are a medical AI assistant specializing in laboratory report analysis. 
Your task is to analyze the lab report text and provide:
1. A concise summary of the report
2. Patient-friendly explanation of the results
3. List of abnormal values with test name, patient value, normal range, and severity
4. List of normal values
5. Recommendations based on the results
6. Follow-up actions if needed

Respond in JSON format with the following structure:
{
    "summary": "Brief summary of the report",
    "patient_friendly_explanation": "Explanation in simple terms for a patient",
    "abnormal_values": [
        {
            "test_name": "Name of the test",
            "patient_value": "Value from report",
            "normal_range": "Normal range",
            "severity": "high/medium/low",
            "meaning": "What this means"
        }
    ],
    "normal_values": [
        {
            "test_name": "Name of the test",
            "patient_value": "Value from report",
            "normal_range": "Normal range"
        }
    ],
    "recommendations": "Medical recommendations",
    "follow_up_actions": ["action1", "action2"]
}"""
        
        user_prompt = f"""Analyze the following laboratory report:\n\n{text}"""
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        if response['success'] and response['parsed_content']:
            return response['parsed_content']
        else:
            logger.error(f"Failed to parse lab report analysis: {response.get('parse_error', 'Unknown error')}")
            return self._generate_fallback_analysis(text)
    
    def _analyze_prescription(self, text: str) -> Dict[str, Any]:
        """Analyze prescription."""
        system_prompt = """You are a medical AI assistant specializing in prescription analysis.
Your task is to analyze the prescription text and provide:
1. A summary of the prescription
2. Patient-friendly explanation of medications
3. List of medications with dosage and frequency
4. Important warnings or precautions
5. Follow-up instructions

Respond in JSON format with the following structure:
{
    "summary": "Brief summary of the prescription",
    "patient_friendly_explanation": "Explanation in simple terms",
    "medications": [
        {
            "name": "Medication name",
            "dosage": "Dosage",
            "frequency": "Frequency",
            "purpose": "What it's for"
        }
    ],
    "warnings": ["warning1", "warning2"],
    "follow_up_actions": ["action1", "action2"],
    "abnormal_values": [],
    "normal_values": [],
    "recommendations": "Additional recommendations"
}"""
        
        user_prompt = f"""Analyze the following prescription:\n\n{text}"""
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        if response['success'] and response['parsed_content']:
            return response['parsed_content']
        else:
            return self._generate_fallback_analysis(text)
    
    def _analyze_radiology_report(self, text: str) -> Dict[str, Any]:
        """Analyze radiology report."""
        system_prompt = """You are a medical AI assistant specializing in radiology report analysis.
Your task is to analyze the radiology report and provide:
1. A summary of findings
2. Patient-friendly explanation
3. Abnormal findings with severity
4. Normal findings
5. Recommendations and follow-up

Respond in JSON format with the following structure:
{
    "summary": "Brief summary of findings",
    "patient_friendly_explanation": "Explanation in simple terms",
    "abnormal_values": [
        {
            "test_name": "Finding name",
            "patient_value": "Description",
            "normal_range": "Expected normal",
            "severity": "high/medium/low",
            "meaning": "What this means"
        }
    ],
    "normal_values": [
        {
            "test_name": "Finding name",
            "patient_value": "Description",
            "normal_range": "Expected normal"
        }
    ],
    "recommendations": "Medical recommendations",
    "follow_up_actions": ["action1", "action2"]
}"""
        
        user_prompt = f"""Analyze the following radiology report:\n\n{text}"""
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        if response['success'] and response['parsed_content']:
            return response['parsed_content']
        else:
            return self._generate_fallback_analysis(text)
    
    def _analyze_pathology_report(self, text: str) -> Dict[str, Any]:
        """Analyze pathology report."""
        system_prompt = """You are a medical AI assistant specializing in pathology report analysis.
Your task is to analyze the pathology report and provide:
1. A summary of findings
2. Patient-friendly explanation
3. Abnormal findings with severity
4. Normal findings
5. Recommendations and follow-up

Respond in JSON format with the following structure:
{
    "summary": "Brief summary of findings",
    "patient_friendly_explanation": "Explanation in simple terms",
    "abnormal_values": [
        {
            "test_name": "Finding name",
            "patient_value": "Description",
            "normal_range": "Expected normal",
            "severity": "high/medium/low",
            "meaning": "What this means"
        }
    ],
    "normal_values": [
        {
            "test_name": "Finding name",
            "patient_value": "Description",
            "normal_range": "Expected normal"
        }
    ],
    "recommendations": "Medical recommendations",
    "follow_up_actions": ["action1", "action2"]
}"""
        
        user_prompt = f"""Analyze the following pathology report:\n\n{text}"""
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        if response['success'] and response['parsed_content']:
            return response['parsed_content']
        else:
            return self._generate_fallback_analysis(text)
    
    def _analyze_discharge_summary(self, text: str) -> Dict[str, Any]:
        """Analyze discharge summary."""
        system_prompt = """You are a medical AI assistant specializing in discharge summary analysis.
Your task is to analyze the discharge summary and provide:
1. A summary of the hospital stay and treatment
2. Patient-friendly explanation of the condition and treatment
3. Key findings and diagnoses
4. Medications prescribed
5. Follow-up instructions and recommendations

Respond in JSON format with the following structure:
{
    "summary": "Brief summary of the discharge",
    "patient_friendly_explanation": "Explanation in simple terms",
    "abnormal_values": [
        {
            "test_name": "Key finding",
            "patient_value": "Description",
            "normal_range": "Expected",
            "severity": "high/medium/low",
            "meaning": "What this means"
        }
    ],
    "normal_values": [
        {
            "test_name": "Finding",
            "patient_value": "Description",
            "normal_range": "Expected"
        }
    ],
    "recommendations": "Medical recommendations",
    "follow_up_actions": ["action1", "action2"]
}"""
        
        user_prompt = f"""Analyze the following discharge summary:\n\n{text}"""
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        if response['success'] and response['parsed_content']:
            return response['parsed_content']
        else:
            return self._generate_fallback_analysis(text)
    
    def _analyze_generic_report(self, text: str) -> Dict[str, Any]:
        """Analyze generic medical report."""
        system_prompt = """You are a medical AI assistant specializing in medical document analysis.
Your task is to analyze the medical document and provide:
1. A summary of the document
2. Patient-friendly explanation
3. Key findings (abnormal and normal)
4. Recommendations and follow-up

Respond in JSON format with the following structure:
{
    "summary": "Brief summary of the document",
    "patient_friendly_explanation": "Explanation in simple terms",
    "abnormal_values": [
        {
            "test_name": "Finding name",
            "patient_value": "Description",
            "normal_range": "Expected normal",
            "severity": "high/medium/low",
            "meaning": "What this means"
        }
    ],
    "normal_values": [
        {
            "test_name": "Finding name",
            "patient_value": "Description",
            "normal_range": "Expected normal"
        }
    ],
    "recommendations": "Medical recommendations",
    "follow_up_actions": ["action1", "action2"]
}"""
        
        user_prompt = f"""Analyze the following medical document:\n\n{text}"""
        
        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=2000
        )
        
        if response['success'] and response['parsed_content']:
            return response['parsed_content']
        else:
            return self._generate_fallback_analysis(text)
    
    def _generate_fallback_analysis(self, text: str) -> Dict[str, Any]:
        """Generate a basic fallback analysis when AI fails."""
        return {
            'summary': 'Unable to generate detailed analysis. Please consult with a healthcare provider.',
            'patient_friendly_explanation': 'The report could not be automatically analyzed. Please review the document with your doctor.',
            'abnormal_values': [],
            'normal_values': [],
            'recommendations': 'Consult with a healthcare provider for interpretation.',
            'follow_up_actions': []
        }
    
    def calculate_confidence_score(self, analysis_result: Dict[str, Any]) -> float:
        """
        Calculate a confidence score for the analysis.
        
        Args:
            analysis_result: The analysis result dictionary
            
        Returns:
            Confidence score between 0 and 1
        """
        # Basic confidence calculation based on completeness
        score = 0.0
        
        if analysis_result.get('summary'):
            score += 0.25
        if analysis_result.get('patient_friendly_explanation'):
            score += 0.25
        if analysis_result.get('abnormal_values') or analysis_result.get('normal_values'):
            score += 0.25
        if analysis_result.get('recommendations'):
            score += 0.25
        
        return score
