import time
from django.utils.deprecation import MiddlewareMixin


class TimingMiddleware(MiddlewareMixin):
    """
    Middleware to add timing information to request headers.
    """
    
    def process_request(self, request):
        request.start_time = time.time()
        return None

    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            response['X-Response-Time'] = f"{duration:.3f}s"
        return response
