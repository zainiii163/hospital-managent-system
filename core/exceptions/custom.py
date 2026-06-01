from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for consistent error responses.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Add custom error structure
        custom_response_data = {
            'error': {
                'type': exc.__class__.__name__,
                'message': str(exc),
                'status_code': response.status_code
            }
        }
        
        # Add validation errors if present
        if hasattr(exc, 'detail') and isinstance(exc.detail, dict):
            custom_response_data['error']['details'] = exc.detail
        
        response.data = custom_response_data
    else:
        # Handle non-API exceptions
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        response = Response({
            'error': {
                'type': 'InternalServerError',
                'message': 'An unexpected error occurred. Please try again later.',
                'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR
            }
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response


class HospitalAPIException(Exception):
    """
    Base exception for hospital management system.
    """
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ResourceNotFoundException(HospitalAPIException):
    """Exception raised when a resource is not found."""
    def __init__(self, message="Resource not found"):
        super().__init__(message, status_code=404)


class ValidationException(HospitalAPIException):
    """Exception raised for validation errors."""
    def __init__(self, message="Validation failed"):
        super().__init__(message, status_code=400)


class PermissionDeniedException(HospitalAPIException):
    """Exception raised for permission errors."""
    def __init__(self, message="Permission denied"):
        super().__init__(message, status_code=403)
