from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied

# ############################################################
# # RBAC-DECORATOR-LOGIC
# ############################################################

def role_required(allowed_roles=[]):
    """
    Custom decorator to restrict access based on CustomUser roles.
    Usage: @role_required(allowed_roles=['admin', 'staff'])
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            
            # 1. AUTHENTICATION CHECK
            if not request.user.is_authenticated:
                messages.warning(request, "Please log in to access this page.")
                return redirect('accounts:login')
            
            # 2. ROLE AUTHORIZATION CHECK
            # Checks if the user's role code exists in the provided list
            if not request.user.role or request.user.role.code not in allowed_roles:
                messages.error(request, "Access Denied: You do not have the required permissions.")
                # You can either redirect or raise a 403 error
                raise PermissionDenied
            
            # 3. SUCCESSFUL VALIDATION
            return view_func(request, *args, **kwargs)
            
        return _wrapped
    return decorator