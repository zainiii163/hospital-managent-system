"""
Test script to verify authentication API endpoints work.
"""
import os
import sys
import django

# Set up Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configure Django
django.setup()

from django.test import RequestFactory
from apps.authentication.views import RegisterView, LoginView
from apps.authentication.services import AuthenticationService
import json

def test_api_endpoints():
    """Test authentication API endpoints."""
    print("Testing Authentication API Endpoints...")
    print("-" * 50)
    
    # Test registration
    print("\n1. Testing Registration...")
    factory = RequestFactory()
    register_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'first_name': 'Test',
        'last_name': 'User',
        'password': 'SecurePass123!',
        'password_confirm': 'SecurePass123!',
        'role': 'patient'
    }
    
    try:
        request = factory.post('/api/auth/register/', json.dumps(register_data), content_type='application/json')
        view = RegisterView.as_view()
        response = view(request)
        print(f"✓ Registration endpoint accessible")
        print(f"  Response status: {response.status_code}")
    except Exception as e:
        print(f"✗ Registration test failed: {str(e)}")
    
    # Test login service directly
    print("\n2. Testing Authentication Service...")
    try:
        # Create a test user
        user_data = {
            'username': 'directtest',
            'email': 'directtest@example.com',
            'first_name': 'Direct',
            'last_name': 'Test',
            'password': 'SecurePass123!',
            'role': 'patient'
        }
        user, tokens = AuthenticationService.register_user(user_data)
        print(f"✓ User created successfully")
        print(f"  Username: {user.username}")
        print(f"  Role: {user.role}")
        print(f"  Email verified: {user.is_email_verified}")
        print(f"  Access token generated: {bool(tokens.get('access_token'))}")
        print(f"  Refresh token generated: {bool(tokens.get('refresh_token'))}")
    except Exception as e:
        print(f"✗ Service test failed: {str(e)}")
    
    print("-" * 50)
    print("API Testing Complete!")

if __name__ == '__main__':
    test_api_endpoints()
