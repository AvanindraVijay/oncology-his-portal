import logging
from django.shortcuts import render
from django.http import JsonResponse

logger = logging.getLogger(__name__)

def is_ajax(request):
    """Check if the request was made via AJAX or expects a JSON response."""
    return request.headers.get('x-requested-with') == 'XMLHttpRequest' or 'application/json' in request.headers.get('Accept', '')

def error_400(request, exception=None):
    if is_ajax(request):
        return JsonResponse({'error': 'Bad Request', 'message': str(exception) if exception else 'Invalid request parameters.'}, status=400)
    return render(request, 'errors/400.html', status=400)

def error_403(request, exception=None):
    if is_ajax(request):
        return JsonResponse({'error': 'Permission Denied', 'message': str(exception) if exception else 'You do not have permission to perform this action.'}, status=403)
    return render(request, 'errors/403.html', status=403)

def error_404(request, exception=None):
    if is_ajax(request):
        return JsonResponse({'error': 'Not Found', 'message': 'The requested resource could not be found.'}, status=404)
    return render(request, 'errors/404.html', status=404)

def error_500(request):
    # Standard Django 500 handler doesn't receive the exception object directly, 
    # but we log it to ensure it's captured in production logs just in case.
    logger.error("Internal Server Error (500) encountered.", exc_info=True)
    
    if is_ajax(request):
        return JsonResponse({'error': 'Internal Server Error', 'message': 'An unexpected error occurred on the server.'}, status=500)
    return render(request, 'errors/500.html', status=500)
