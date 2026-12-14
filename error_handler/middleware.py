import logging
from django.shortcuts import render
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.conf import settings

logger = logging.getLogger(__name__)

class GlobalExceptionMiddleware:
    """
    Middleware to catch all exceptions and render custom error pages across all apps.
    This ensures error handling is connected everywhere in the project.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # Check if the request expects JSON or the response is JSON
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.headers.get('Accept') == 'application/json'
        is_json_response = response.get('Content-Type') == 'application/json'

        # If it's not an AJAX request and not a JSON response, we can render HTML
        if not is_ajax and not is_json_response:
            if response.status_code == 400:
                return render(request, 'errors/400.html', status=400)
            elif response.status_code == 403:
                return render(request, 'errors/403.html', status=403)
            elif response.status_code == 404:
                return render(request, 'errors/404.html', status=404)
            elif response.status_code == 500 and not settings.DEBUG:
                return render(request, 'errors/500.html', status=500)
            
        return response

    def process_exception(self, request, exception):
        # Log the exception for debugging
        logger.error(f"Global exception caught: {exception}", exc_info=True)
        
        # Route specific exceptions to their respective error pages
        if isinstance(exception, Http404):
            return render(request, 'errors/404.html', status=404)
        elif isinstance(exception, PermissionDenied):
            return render(request, 'errors/403.html', status=403)
            
        # For all other exceptions (500 Internal Server Error)
        # Only show the custom 500 page if DEBUG is False to allow local debugging,
        # or you can remove `and not settings.DEBUG` to force it even in local development.
        if not settings.DEBUG:
            return render(request, 'errors/500.html', status=500)
        
        # If DEBUG=True and it's a 500, let Django handle it and show the detailed error traceback
        return None
