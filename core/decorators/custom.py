from functools import wraps
from django.http import JsonResponse
from rest_framework import status


def require_roles(allowed_roles):
    """
    Decorator to restrict access to specific user roles.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return JsonResponse(
                    {'error': 'Authentication required'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            if request.user.role not in allowed_roles:
                return JsonResponse(
                    {'error': 'Permission denied'},
                    status=status.HTTP_403_FORBIDDEN
                )
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator


def log_execution_time(view_func):
    """
    Decorator to log execution time of a view.
    """
    import time
    import logging
    
    logger = logging.getLogger(__name__)
    
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        start_time = time.time()
        response = view_func(request, *args, **kwargs)
        execution_time = time.time() - start_time
        logger.info(
            f"View {view_func.__name__} executed in {execution_time:.2f}s"
        )
        return response
    return _wrapped_view
