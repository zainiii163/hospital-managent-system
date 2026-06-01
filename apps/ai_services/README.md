# AI Services - Symptom Checker Module

## Overview
This module provides an AI-powered symptom checker using OpenAI API integration with Django REST Framework.

## Features

### Backend Components
- **OpenAI Integration**: Seamless integration with OpenAI GPT models for medical analysis
- **Prompt Engineering**: Specialized medical prompts with safety guidelines
- **Safety Checks**: Input validation, output validation, and emergency detection
- **Response Formatting**: Structured JSON responses with urgency levels and recommendations
- **Rate Limiting**: Configurable rate limiting for API endpoints (10-30 requests/hour)
- **Audit Logging**: Complete logging of all AI service calls

### Frontend Components
- **Conversational UI**: Chat-style interface with message bubbles
- **Real-time Feedback**: Typing indicators and loading states
- **Smooth Animations**: Glassmorphism design with CSS animations
- **Responsive Design**: Mobile-friendly layout
- **Medical Disclaimers**: Prominent medical disclaimers and emergency information
- **Export Functionality**: Export chat history to text file

## API Endpoints

### Symptom Checker
- `POST /ai-services/api/symptom-checker/` - Analyze symptoms with AI
- Rate limited: 10 requests/hour per IP

### Follow-up Questions
- `POST /ai-services/api/follow-up-questions/` - Get follow-up questions
- Rate limited: 20 requests/hour per IP

### Condition Explanation
- `POST /ai-services/api/condition-explanation/` - Get detailed condition information
- Rate limited: 30 requests/hour per IP

### Frontend Page
- `GET /ai-services/symptom-checker/` - Symptom checker chat interface

## Configuration

### Environment Variables
Add to your `.env` file:
```
OPENAI_API_KEY=your_openai_api_key_here
AI_MODEL=gpt-4
```

### Settings
The following settings are configured in `config/settings/base.py`:
```python
OPENAI_API_KEY = env('OPENAI_API_KEY', default='')
AI_MODEL = env('AI_MODEL', default='gpt-4')
```

## Usage

### Frontend Access
1. Navigate to `/ai-services/symptom-checker/`
2. Optionally provide age, gender, and additional context
3. Describe symptoms in the chat input
4. Receive AI-powered analysis with:
   - Possible conditions with probability levels
   - Urgency assessment (low/medium/high/emergency)
   - Recommended departments
   - Home care suggestions
   - Warning signs to watch for

### API Usage Example
```python
import requests

headers = {
    'Authorization': 'Bearer YOUR_ACCESS_TOKEN',
    'Content-Type': 'application/json'
}

data = {
    'symptoms': 'I have a severe headache for the past 2 days with nausea',
    'patient_age': 35,
    'patient_gender': 'female'
}

response = requests.post(
    '/ai-services/api/symptom-checker/',
    headers=headers,
    json=data
)

result = response.json()
```

## Safety Features

### Input Validation
- Minimum 10 characters required for symptom descriptions
- Maximum 2000 characters
- Blocked pattern detection for inappropriate content
- Emergency keyword detection

### Output Validation
- Mandatory medical disclaimer
- Definitive diagnosis prevention
- Prescription recommendation blocking
- Urgency level validation
- Condition count limiting (max 5)

### Emergency Detection
Automatically detects emergency situations such as:
- Chest pain
- Difficulty breathing
- Severe bleeding
- Loss of consciousness
- Stroke symptoms
- Severe allergic reactions

## Models

### AIServiceLog
Logs all AI service calls with:
- Service type
- User and patient information
- Request/response data
- Processing time
- Model used
- Status tracking

### MedicalKnowledgeBase
Manages medical knowledge entries:
- Categories (symptoms, diseases, treatments, etc.)
- Confidence scoring
- Active/inactive status
- Source tracking

### AIModelTraining
Tracks AI model training:
- Model versioning
- Performance metrics
- Training parameters
- Active model management

## Admin Interface
All models include comprehensive admin interfaces with:
- Filtering and search capabilities
- Bulk actions (activate/deactivate)
- Read-only fields for automated data
- Date hierarchy navigation

## Security Considerations

1. **Never provides definitive diagnoses** - Always suggests possibilities
2. **Always includes medical disclaimers** - Prominent disclaimers on all responses
3. **Rate limiting** - Prevents abuse and manages API costs
4. **Audit logging** - All calls are logged for compliance
5. **Input sanitization** - All user inputs are validated and sanitized
6. **Emergency prioritization** - Emergency situations are flagged immediately

## Dependencies
- `openai>=1.10.0` - OpenAI API client
- `django-ratelimit` - Rate limiting middleware
- `djangorestframework` - REST API framework

## File Structure
```
apps/ai_services/
├── admin.py                      # Admin configuration
├── apps.py                       # App configuration
├── models.py                     # Database models
├── serializers.py                # DRF serializers
├── services/
│   ├── __init__.py
│   ├── openai_client.py         # OpenAI API wrapper
│   ├── prompts.py               # Prompt templates
│   ├── safety_checks.py         # Validation utilities
│   ├── response_formatter.py    # Response formatting
│   └── symptom_checker_service.py  # Main service logic
├── static/
│   ├── css/
│   │   └── symptom_checker.css  # Frontend styles
│   └── js/
│       └── symptom_checker.js   # Frontend JavaScript
├── templates/
│   └── ai_services/
│       └── symptom_checker.html # Frontend template
├── urls.py                      # URL routing
└── views.py                     # API views
```

## Medical Disclaimer
**IMPORTANT**: This AI-powered symptom checker is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition. If you think you may have a medical emergency, call your doctor or emergency services immediately.
