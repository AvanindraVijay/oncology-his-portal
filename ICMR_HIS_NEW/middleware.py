"""
Custom middleware for security enhancements:
- Disable caching for authenticated pages to prevent back-button security issues
- Add security headers
"""

from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponse
from django.shortcuts import redirect
from django.contrib import messages
from rbac.models import ScreenMaster
from rbac.context_processors import _role_code_for_user
from django.db.models import Q

class NoCacheMiddleware(MiddlewareMixin):
    """
    Middleware to prevent caching of authenticated pages.
    This fixes the browser back-button security issue where users can access
    authenticated pages without re-authenticating.
    """
    
    def process_response(self, request, response):
        """
        Add cache-control headers to prevent browser caching of sensitive pages.
        """
        # If user is authenticated, prevent all caching
        if request.user.is_authenticated:
            # Prevent caching completely for authenticated requests
            response['Cache-Control'] = 'no-cache, no-store, max-age=0, must-revalidate, private'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
            
            # Additional security headers
            response['X-Frame-Options'] = 'SAMEORIGIN'
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-XSS-Protection'] = '1; mode=block'
            response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Also prevent caching on login/logout pages
        if request.path in ['/accounts/login/', '/accounts/logout/', '/accounts/signup/']:
            response['Cache-Control'] = 'no-cache, no-store, max-age=0, must-revalidate, private'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response


SCREEN_DEPENDENT_URLS = {
    "patient-registry:registration": {
        "patient-registry:save_section1",
        "patient-registry:save_section2",
        "patient-registry:save_section3",
        "patient-registry:save_section4",
        "patient-registry:save_section5",
        "patient-registry:save_clinical_documents",
        "patient-registry:remove_clinical_document",
        "patient-registry:edit_registration",
        "patient-registry:edit_registration_edit",
    },
    "accounts:user_list": {
        "accounts:edit_user",
        "accounts:approve_user",
        "accounts:delete_user",
    },
    "dashboard:doctor_dashboard": {
        "dashboard:patient_dashboard",
        "dashboard:create_schedule",
        "dashboard:edit_schedule",
        "dashboard:delete_schedule",
    },
    "dashboard:resident_home": {
        "dashboard:patient_dashboard",
        "dashboard:create_schedule",
        "dashboard:edit_schedule",
        "dashboard:delete_schedule",
    },
    "dashboard:patient_dashboard": {
        "core_from:patient_detail",
        "core_from:patient_detail_edit",
        "core_from:treatment_details",
        "dashboard:create_schedule",
        "dashboard:edit_schedule",
        "dashboard:delete_schedule",
        "dashboard:patient_dashboard_registry_section",
        "day_care:patient_daycare",
        "day_care:delete_entry",
        "radiation_therapy:list",
        "radiation_therapy:create",
        "radiation_therapy:edit",
        "radiation_therapy:view",
        "radiation_therapy:delete",
        "chemo_chart:index",
        "chemo_chart:create",
        "chemo_chart:protocol_detail_json",
        "surgery:list",
        "surgery:create",
        "surgery:edit",
        "surgery:delete",
        "patient-registry:edit_registration",
        "patient-registry:edit_registration_edit",
        "FollowUp:index",
        "FollowUp:followup_form",
        "FollowUp:edit_followup",
        "FollowUp:view_followup",
    },
    "day_care:drug_administration": {
        "day_care:patient_daycare",
        "day_care:delete_entry",
        "day_care:api_daycare_entries",
        "day_care:api_daycare_entry",
        "day_care:api_patient_chemo",
        "day_care:patient_search",
    },
    "core_from:core_form": {
        "core_from:patient_detail",
        "core_from:patient_detail_edit",
        "core_from:patient_delete",
        "chemo_chart:index",
        "chemo_chart:create",
        "chemo_chart:protocol_detail_json",
        "radiation_therapy:list",
        "radiation_therapy:create",
        "radiation_therapy:edit",
        "radiation_therapy:view",
        "radiation_therapy:delete",
        "surgery:list",
        "surgery:create",
        "surgery:edit",
        "surgery:delete",
        "day_care:drug_administration",
        "day_care:patient_daycare",
        "FollowUp:index",
        "FollowUp:followup_form",
        "FollowUp:edit_followup",
        "FollowUp:view_followup",
    },
}


class RBACMiddleware(MiddlewareMixin):
    """
    Middleware to enforce RBAC access control by checking the requested path against
    the user's allowed screens defined in the Access Control configuration.
    """
    def process_view(self, request, view_func, view_args, view_kwargs):
        path = request.path
        
        # 1. Define Public Paths (Accessible WITHOUT login)
        public_paths = ['/', '/dashboard/']
        public_prefixes = [
            '/accounts/login/',
            '/accounts/signup/',
            '/accounts/logout/',
            '/accounts/forgot-password/',
            '/accounts/set-new-password/',
            '/accounts/api/check-email/',
            '/accounts/api/departments-for-role/',
            '/static/',
            '/media/',
            '/captcha/',
        ]
        
        is_public = path in public_paths or any(path.startswith(prefix) for prefix in public_prefixes)
        
        # 2. Strict Authentication Check
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            if is_public:
                return None
            # Redirect unauthenticated users to login, storing the requested path for redirect (optional but good practice)
            messages.error(request, "Please log in to access this page.")
            return redirect("accounts:login")
            
        # Superusers bypass all RBAC checks
        if request.user.is_superuser:
            return None
            
        # 3. Exempt Paths for AUTHENTICATED users
        # These are paths that any logged-in user can access regardless of their role.
        # This protects your APIs from anonymous access while keeping them functional for logged-in users.
        exempt_paths = [
            '/dashboard/',
        ]
        exempt_prefixes = [
            '/admin/',
            '/dashboard/ui-kit/',
            '/dashboard/api/',
            '/dashboard/profile/',
            '/dashboard/settings/',
            '/dashboard/user-home/',
            '/cancer-registry/api/',
            '/cancer-registry/submit-core/',
            '/cancer-registry/reset-form/',
            '/day-care/api/',
            '/patient-registry/save-section',
            # Allow common account actions for authenticated users
            '/accounts/api/notifications/',
            '/accounts/api/patient-notifications/',
            '/accounts/users/create-staff/',
        ]
        
        # If it's a public path or an explicitly exempt authenticated path, let it pass
        if is_public or path in exempt_paths or any(path.startswith(prefix) for prefix in exempt_prefixes):
            return None
            
        resolved_url_name = (
            request.resolver_match.view_name
            if request.resolver_match
            else ""
        )
            
        role_code = _role_code_for_user(request.user)
        if not role_code:
            messages.error(request, "You do not have a role assigned. Please contact the administrator.")
            return redirect("dashboard:landing")
            
        screens = ScreenMaster.objects.filter(
            Q(module__isnull=True) | Q(module__status=True),
            Q(sub_module__isnull=True) | Q(sub_module__status=True),
            status=True,
            access_controls__role__role=role_code,
            access_controls__role__status=True,
        )
        
        allowed_url_names = set()
        allowed_paths = []
        for screen in screens:
            url = screen.screen_url
            if ":" in url and not url.startswith(("http://", "https://")):
                allowed_url_names.add(url)
                continue

            if not url.startswith("/") and not url.startswith("http"):
                url = "/" + url
            allowed_paths.append(url)

        # Always allow the default dashboard (and patient dashboard for clinical roles)
        if role_code == "admin":
            allowed_url_names.add("dashboard:admin_home")
        elif role_code == "receptionist":
            allowed_url_names.add("dashboard:receptionist_dashboard")
        elif role_code == "resident":
            allowed_url_names.update(
                {"dashboard:resident_home", "dashboard:patient_dashboard"}
            )
        else:
            allowed_url_names.update(
                {
                    "dashboard:user_home",
                    "dashboard:doctor_dashboard",
                    "dashboard:patient_dashboard",
                }
            )

        for parent_url, dependent_urls in SCREEN_DEPENDENT_URLS.items():
            if parent_url in allowed_url_names:
                allowed_url_names.update(dependent_urls)
            
        has_access = resolved_url_name in allowed_url_names
        if not has_access:
            for allowed in allowed_paths:
                # To prevent path leakage (e.g. '/reports' giving access to '/reports-sensitive'),
                # we only allow exact match, or if the path is exactly the allowed path plus a trailing slash,
                # or if the allowed path ends with a slash and the path starts with it.
                if path == allowed or path == allowed + '/' or (allowed.endswith('/') and path.startswith(allowed)):
                    has_access = True
                    break
                
        if not has_access:
            messages.error(request, "You do not have access to this page.")
            if role_code == "admin":
                return redirect("dashboard:admin_home")
            elif role_code == "receptionist":
                return redirect("dashboard:receptionist_dashboard")
            elif role_code == "resident":
                return redirect("dashboard:resident_home")
            else:
                return redirect("dashboard:user_home")
                
        return None


from django.utils import translation

class UserLanguageMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if hasattr(request, 'user') and request.user.is_authenticated:
            try:
                lang = request.user.usersettings.language
                if lang:
                    translation.activate(lang)
                    request.LANGUAGE_CODE = translation.get_language()
            except Exception:
                pass
