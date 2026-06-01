# How to Test AI Services with Real OpenAI API

## AI Services Status

All AI services are now using **real OpenAI API** (GPT-4):

✓ **Symptom Checker** - `/api/ai-services/api/symptom-checker/`
✓ **Treatment Recommendations** - `/api/ai-services/api/treatment/`
✓ **Risk Assessment** - `/api/ai-services/api/risk-assessment/`
✓ **Medical Report Analysis** - `/api/ai-services/api/reports/`
✓ **Healthcare Chatbot** - `/api/ai-services/api/chatbot/message/`

## Testing Methods

### Method 1: Using Django Shell (Recommended)

```bash
cd "d:/hospital management system"
.\venv\Scripts\activate
python manage.py shell
```

Then run:

```python
from apps.ai_services.services.openai_client import OpenAIClient

# Test OpenAI connection
client = OpenAIClient()
response = client.chat_completion(
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say 'AI is working!'"}
    ],
    temperature=0.7,
    max_tokens=50
)

print("Success:", response['success'])
print("Response:", response['content'])
print("Model:", response['model'])
```

### Method 2: Test Individual Services

#### Test Treatment Recommendation

```python
from apps.ai_services.services.openai_client import OpenAIClient

client = OpenAIClient()
response = client.generate_structured_response(
    system_prompt="You are a medical AI assistant. Provide treatment options in JSON format.",
    user_prompt="Provide treatment for Type 2 Diabetes",
    temperature=0.3,
    max_tokens=500
)

print("Success:", response['success'])
print("Content:", response.get('parsed_content'))
```

#### Test Risk Assessment

```python
from apps.ai_services.services.openai_client import OpenAIClient

client = OpenAIClient()
response = client.generate_structured_response(
    system_prompt="You are a medical AI assistant for risk assessment. Provide JSON response.",
    user_prompt="Assess cardiovascular risk for a 55-year-old smoker with high blood pressure",
    temperature=0.3,
    max_tokens=500
)

print("Success:", response['success'])
print("Content:", response.get('parsed_content'))
```

### Method 3: Via API Endpoints (After Starting Server)

1. Start the development server:
```bash
cd "d:/hospital management system"
.\venv\Scripts\activate
python manage.py runserver
```

2. Get JWT token by logging in:
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

3. Test AI services with the token:

**Treatment Recommendation:**
```bash
curl -X POST http://localhost:8000/api/ai-services/api/treatment/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "diagnosis": "Type 2 Diabetes",
    "patient_context": {"age": 45, "weight": "80kg"}
  }'
```

**Risk Assessment:**
```bash
curl -X POST http://localhost:8000/api/ai-services/api/risk-assessment/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_data": {
      "age": 55,
      "blood_pressure": "140/90",
      "smoker": true
    },
    "assessment_type": "cardiovascular"
  }'
```

**Symptom Checker:**
```bash
curl -X POST http://localhost:8000/api/ai-services/api/symptom-checker/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symptoms": "Headache and fever for 2 days",
    "patient_age": 30,
    "patient_gender": "male"
  }'
```

**Chatbot (No auth required):**
```bash
curl -X POST http://localhost:8000/api/ai-services/api/chatbot/message/ \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What are the hospital visiting hours?",
    "session_id": ""
  }'
```

### Method 4: Check AI Service Logs

After testing, check the logs to verify AI was used:

```python
from apps.ai_services.models import AIServiceLog

# Get recent AI service calls
logs = AIServiceLog.objects.order_by('-created_at')[:10]

for log in logs:
    print(f"Service: {log.service_type}")
    print(f"Status: {log.status}")
    print(f"Model: {log.model_used}")
    print(f"Processing Time: {log.processing_time_ms}ms")
    print("-" * 40)
```

## Verification Checklist

- [ ] OpenAI API key is configured in `.env.development`
- [ ] OpenAI package is installed (`openai==1.10.0`)
- [ ] All AI services return responses (not mock data)
- [ ] Responses include `model_used` field (shows which AI model)
- [ ] AI service logs show actual model names (gpt-4)
- [ ] Processing time is recorded (shows real API calls)

## Expected Results

When using real AI:
- Responses will be varied and context-aware
- `model_used` will show "gpt-4" or similar
- Processing time will be 1-5 seconds (API call time)
- AI service logs will have real model names
- Responses will include detailed, medical-grade information
