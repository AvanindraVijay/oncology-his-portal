# ICMR_HIS_NEW/decorators.py

from functools import wraps
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages

def hide_ids_in_url(param_mappings, model_classes=None, optional=None, clear_on=None, fallback_url='dashboard:user_home'):
    """
    Decorator to intercept URL parameters (like patient_id, core_id, surgery_id, etc.),
    save them to the session, and redirect GET requests to the 'clean' version of the URL.
    If the parameters are not in the URL, retrieves them from the session and injects them
    into the view's arguments (kwargs).
    
    param_mappings: dict mapping url parameter name to session key suffix.
                    e.g., {'patient_id': 'patient_id', 'core_id': 'patient_id'}
    model_classes: dict mapping parameter name to the Model class for validation.
    optional: list/set of parameter names that are optional (do not error if missing).
    clear_on: dict mapping url_name to list of parameter names to clear from session.
    """
    if optional is None:
        optional = []
    if clear_on is None:
        clear_on = {}
    if model_classes is None:
        model_classes = {}

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            resolver_match = request.resolver_match
            url_name = resolver_match.url_name if resolver_match else None
            
            # Clear any session parameters configured for this URL name
            if url_name and url_name in clear_on:
                for param in clear_on[url_name]:
                    session_suffix = param_mappings.get(param)
                    if session_suffix:
                        session_key = f'active_{session_suffix}'
                        if session_key in request.session:
                            del request.session[session_key]

            # Check if any mapped parameter is present in the URL kwargs
            redirect_needed = False
            for param, session_suffix in param_mappings.items():
                val = kwargs.get(param)
                if val is not None:
                    # Validate against model if provided
                    model_class = model_classes.get(param)
                    if model_class:
                        try:
                            if not model_class.objects.filter(pk=val).exists():
                                messages.error(request, f"The selected record does not exist.")
                                return redirect(fallback_url)
                        except Exception:
                            pass
                    request.session[f'active_{session_suffix}'] = val
                    redirect_needed = True
            
            # Only redirect on GET requests to preserve POST data
            if redirect_needed and request.method == 'GET':
                if resolver_match:
                    namespace = resolver_match.namespace
                    clean_url_name = f"{namespace}:{url_name}" if namespace else url_name
                    try:
                        # Build the clean redirect URL by reversing the same pattern name without args
                        redirect_url = reverse(clean_url_name)
                        # Keep original GET query parameters if any
                        if request.GET:
                            redirect_url += '?' + request.GET.urlencode()
                        return redirect(redirect_url)
                    except Exception:
                        # Fallback if clean URL pattern is not found or reversing fails
                        pass

            # If parameters are not in URL, fetch them from session and inject into kwargs
            for param, session_suffix in param_mappings.items():
                val = kwargs.get(param)
                if val is None:
                    session_val = request.session.get(f'active_{session_suffix}')
                    if session_val is not None:
                        # Validate against model if provided
                        model_class = model_classes.get(param)
                        if model_class:
                            try:
                                if not model_class.objects.filter(pk=session_val).exists():
                                    # Clear invalid session ID
                                    del request.session[f'active_{session_suffix}']
                                    messages.error(request, f"The selected record no longer exists.")
                                    return redirect(fallback_url)
                            except Exception:
                                pass
                        kwargs[param] = session_val
                    else:
                        # Required parameter not found anywhere (not in URL and not in session)
                        if param in optional:
                            continue
                        messages.error(request, f"Required session data for '{param}' is missing.")
                        return redirect(fallback_url)
            
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
