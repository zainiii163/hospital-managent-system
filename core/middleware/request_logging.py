import time
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log all incoming requests with timing information.
    """
    
    def process_request(self, request):
        request.start_time = time.time()
        logger.info(f"Incoming {request.method} request to {request.path}")
        return None

    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            logger.info(
                f"Response for {request.method} {request.path} - "
                f"Status: {response.status_code}, Duration: {duration:.2f}s"
            )
        return response
