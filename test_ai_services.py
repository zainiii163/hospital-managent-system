"""
Test script to verify AI services are using real OpenAI API.
Run with: python test_ai_services.py
"""
import os
import django
import json

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.development')
django.setup()

from rest_framework.test import APIClient
from apps.authentication.models import User

def test_ai_services():
    """Test all AI services to verify they're using real OpenAI API."""
    
    # Create test client
    client = APIClient()
    
    # Create or get test user
    try:
        user = User.objects.get(username='testuser')
    except User.DoesNotExist:
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='TestPass123!',
            role='doctor'
        )
    
    # Login and get token
    response = client.post('/api/auth/login/', {
        'username': 'testuser',
        'password': 'TestPass123!'
    })
    
    if response.status_code == 200:
        token = response.data['access']
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        print("✓ Authentication successful")
    else:
        print("✗ Authentication failed")
        return
    
    print("\n" + "="*60)
    print("TESTING AI SERVICES WITH REAL OPENAI API")
    print("="*60 + "\n")
    
    # Test 1: Symptom Checker
    print("1. Testing Symptom Checker...")
    response = client.post('/api/ai-services/api/symptom-checker/', {
        'symptoms': 'I have a headache and fever for 2 days',
        'patient_age': 30,
        'patient_gender': 'male'
    })
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Success - AI analysis generated")
        print(f"   Model used: {response.data.get('metadata', {}).get('model', 'N/A')}")
    else:
        print(f"   ✗ Failed: {response.data}")
    
    # Test 2: Treatment Recommendation
    print("\n2. Testing Treatment Recommendation...")
    response = client.post('/api/ai-services/api/treatment/', {
        'diagnosis': 'Type 2 Diabetes',
        'patient_context': {
            'age': 45,
            'weight': '80kg',
            'allergies': ['penicillin']
        }
    })
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Success - Treatment recommendations generated")
        print(f"   Model used: {response.data.get('model_used', 'N/A')}")
        if response.data.get('data', {}).get('treatment_options'):
            print(f"   Treatment options found: {len(response.data['data']['treatment_options'])}")
    else:
        print(f"   ✗ Failed: {response.data}")
    
    # Test 3: Risk Assessment
    print("\n3. Testing Risk Assessment...")
    response = client.post('/api/ai-services/api/risk-assessment/', {
        'patient_data': {
            'age': 55,
            'blood_pressure': '140/90',
            'cholesterol': 240,
            'smoker': True,
            'family_history': 'heart disease'
        },
        'assessment_type': 'cardiovascular'
    })
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Success - Risk assessment generated")
        print(f"   Model used: {response.data.get('model_used', 'N/A')}")
        print(f"   Risk level: {response.data.get('data', {}).get('risk_level', 'N/A')}")
        print(f"   Risk score: {response.data.get('data', {}).get('risk_score', 'N/A')}")
    else:
        print(f"   ✗ Failed: {response.data}")
    
    # Test 4: Chatbot
    print("\n4. Testing Healthcare Chatbot...")
    response = client.post('/api/ai-services/api/chatbot/message/', {
        'message': 'What are the hospital visiting hours?',
        'session_id': ''
    })
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✓ Success - Chatbot response generated")
        print(f"   Category: {response.data.get('category', 'N/A')}")
        print(f"   Tokens used: {response.data.get('tokens_used', 'N/A')}")
    else:
        print(f"   ✗ Failed: {response.data}")
    
    print("\n" + "="*60)
    print("TESTING COMPLETE")
    print("="*60 + "\n")
    
    # Check AI Service Logs
    print("Recent AI Service Logs:")
    from apps.ai_services.models import AIServiceLog
    recent_logs = AIServiceLog.objects.order_by('-created_at')[:5]
    for log in recent_logs:
        print(f"  - {log.service_type}: {log.status} (Model: {log.model_used or 'N/A'})")

if __name__ == '__main__':
    test_ai_services()
