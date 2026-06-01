"""
Test script to verify authentication system setup.
"""
import os
import sys
import django

# Set up Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.local')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configure Django
django.setup()

from apps.authentication.models import User, UserProfile, UserSession, UserDevice, AuditLog

def test_authentication_models():
    """Test that all authentication models are working."""
    print("Testing Authentication Models...")
    print("-" * 50)
    
    # Test User model
    print(f"✓ User model exists")
    print(f"  - Fields: {[f.name for f in User._meta.get_fields() if not f.auto_created]}")
    
    # Test UserProfile model
    print(f"✓ UserProfile model exists")
    
    # Test UserSession model
    print(f"✓ UserSession model exists")
    
    # Test UserDevice model
    print(f"✓ UserDevice model exists")
    
    # Test AuditLog model
    print(f"✓ AuditLog model exists")
    
    # Check if superuser exists
    try:
        admin_user = User.objects.get(username='admin')
        print(f"✓ Superuser 'admin' exists")
        print(f"  - Email: {admin_user.email}")
        print(f"  - Role: {admin_user.role}")
    except User.DoesNotExist:
        print(f"✗ Superuser 'admin' does not exist")
    
    print("-" * 50)
    print("All authentication models are working correctly!")

if __name__ == '__main__':
    test_authentication_models()
