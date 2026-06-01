"""
JWT Token handling utilities for authentication.
"""
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.settings import api_settings
from django.conf import settings
from django.utils import timezone
import secrets


class TokenManager:
    """
    Manages JWT token generation, validation, and refresh.
    """
    
    @staticmethod
    def generate_tokens(user):
        """
        Generate access and refresh tokens for a user.
        
        Args:
            user: User instance
            
        Returns:
            dict: Contains access_token, refresh_token, and token_type
        """
        refresh = RefreshToken.for_user(user)
        
        # Add custom claims
        refresh['user_id'] = user.id
        refresh['email'] = user.email
        refresh['role'] = user.role
        refresh['full_name'] = user.full_name
        
        access_token = refresh.access_token
        access_token['user_id'] = user.id
        access_token['email'] = user.email
        access_token['role'] = user.role
        access_token['full_name'] = user.full_name
        
        return {
            'access_token': str(access_token),
            'refresh_token': str(refresh),
            'token_type': 'Bearer',
            'expires_in': api_settings.ACCESS_TOKEN_LIFETIME.total_seconds()
        }
    
    @staticmethod
    def refresh_token(refresh_token):
        """
        Refresh an access token using a refresh token.
        
        Args:
            refresh_token: Refresh token string
            
        Returns:
            dict: Contains new access_token and refresh_token
        """
        try:
            refresh = RefreshToken(refresh_token)
            
            # Blacklist the old refresh token if rotation is enabled
            if api_settings.ROTATE_REFRESH_TOKENS:
                refresh.blacklist()
            
            # Generate new tokens
            new_refresh = refresh if not api_settings.ROTATE_REFRESH_TOKENS else RefreshToken.for_user(refresh['user_id'])
            access_token = new_refresh.access_token
            
            # Add custom claims
            access_token['user_id'] = new_refresh['user_id']
            access_token['email'] = new_refresh.get('email', '')
            access_token['role'] = new_refresh.get('role', '')
            access_token['full_name'] = new_refresh.get('full_name', '')
            
            return {
                'access_token': str(access_token),
                'refresh_token': str(new_refresh),
                'token_type': 'Bearer',
                'expires_in': api_settings.ACCESS_TOKEN_LIFETIME.total_seconds()
            }
        except Exception as e:
            raise ValueError(f"Invalid refresh token: {str(e)}")
    
    @staticmethod
    def blacklist_token(refresh_token):
        """
        Blacklist a refresh token (for logout).
        
        Args:
            refresh_token: Refresh token string
        """
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception as e:
            raise ValueError(f"Unable to blacklist token: {str(e)}")
    
    @staticmethod
    def get_token_payload(token):
        """
        Get payload from a JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            dict: Token payload
        """
        try:
            access_token = AccessToken(token)
            return access_token.payload
        except Exception as e:
            raise ValueError(f"Invalid token: {str(e)}")
    
    @staticmethod
    def verify_token(token):
        """
        Verify if a token is valid and not expired.
        
        Args:
            token: JWT token string
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            AccessToken(token)
            return True
        except Exception:
            return False


def get_client_ip(request):
    """
    Get client IP address from request.
    
    Args:
        request: HTTP request object
        
    Returns:
        str: Client IP address
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_user_agent(request):
    """
    Get user agent from request.
    
    Args:
        request: HTTP request object
        
    Returns:
        str: User agent string
    """
    return request.META.get('HTTP_USER_AGENT', '')


def parse_user_agent(user_agent):
    """
    Parse user agent string to extract browser and OS information.
    
    Args:
        user_agent: User agent string
        
    Returns:
        dict: Contains browser, os, and device_type
    """
    user_agent = user_agent.lower()
    
    # Detect browser
    browser = 'Unknown'
    if 'chrome' in user_agent:
        browser = 'Chrome'
    elif 'firefox' in user_agent:
        browser = 'Firefox'
    elif 'safari' in user_agent:
        browser = 'Safari'
    elif 'edge' in user_agent:
        browser = 'Edge'
    elif 'opera' in user_agent:
        browser = 'Opera'
    
    # Detect OS
    os = 'Unknown'
    if 'windows' in user_agent:
        os = 'Windows'
    elif 'mac' in user_agent or 'osx' in user_agent:
        os = 'macOS'
    elif 'linux' in user_agent:
        os = 'Linux'
    elif 'android' in user_agent:
        os = 'Android'
    elif 'ios' in user_agent or 'iphone' in user_agent or 'ipad' in user_agent:
        os = 'iOS'
    
    # Detect device type
    device_type = 'Desktop'
    if 'mobile' in user_agent or 'android' in user_agent or 'ios' in user_agent or 'iphone' in user_agent:
        device_type = 'Mobile'
    elif 'tablet' in user_agent or 'ipad' in user_agent:
        device_type = 'Tablet'
    
    return {
        'browser': browser,
        'os': os,
        'device_type': device_type
    }
