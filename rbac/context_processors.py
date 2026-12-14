from collections import OrderedDict

from django.urls import NoReverseMatch, reverse

from django.db.models import Q

from django.utils import timezone
from .models import AccessControlMaster, ScreenMaster, UserRoleMapping, TemporaryRoleDelegation


def _role_code_for_user(user):
    if not user.is_authenticated:
        return ""
    if user.is_superuser:
        return "admin"
        
    # Check for active temporary delegations first
    active_delegation = TemporaryRoleDelegation.objects.filter(
        delegated_to=user,
        is_active=True,
        start_time__lte=timezone.now(),
        end_time__gt=timezone.now()
    ).order_by('-start_time').first()
    
    if active_delegation:
        return active_delegation.role.role
        
    try:
        return user.rbac_role_mapping.role.role
    except UserRoleMapping.DoesNotExist:
        return user.role.code if user.role else ""


def _href_for_screen(screen):
    try:
        return reverse(screen.screen_url)
    except NoReverseMatch:
        url = screen.screen_url
        if not url.startswith("/") and not url.startswith("http"):
            return "/" + url
        return url


def _is_active_screen(request, screen):
    if screen.screen_name == "Dashboard" and request.resolver_match:
        return request.resolver_match.url_name in {
            "admin_home",
            "doctor_dashboard",
            "resident_home",
            "receptionist_dashboard",
            "user_home",
        }
    if ":" in screen.screen_url:
        return request.resolver_match and (
            request.resolver_match.url_name == screen.screen_url.split(":")[-1]
        )
    
    url = screen.screen_url
    if not url.startswith("/") and not url.startswith("http"):
        url = "/" + url
    return request.path.startswith(url)


def _default_dashboard_screen(role_code, user):
    if user.is_superuser or role_code == "admin":
        url_name = "dashboard:admin_home"
    elif role_code == "receptionist":
        url_name = "dashboard:receptionist_dashboard"
    elif role_code == "resident":
        url_name = "dashboard:resident_home"
    else:
        url_name = "dashboard:doctor_dashboard"

    return {
        "module": "Main Menu",
        "screens": [
            {
                "name": "Dashboard",
                "href": reverse(url_name),
                "url_name": url_name.split(":")[-1],
                "is_active": False,
                "icon": "fas fa-chart-pie",
            }
        ],
        "sub_modules": []
    }


def rbac_sidebar(request):
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {"rbac_sidebar_groups": []}

    role_code = _role_code_for_user(user)
    screens = ScreenMaster.objects.none()

    if role_code:
        screens = (
            ScreenMaster.objects.filter(
                Q(module__isnull=True) | Q(module__status=True),
                Q(sub_module__isnull=True) | Q(sub_module__status=True),
                status=True,
                access_controls__role__role=role_code,
                access_controls__role__status=True,
            )
            .select_related("module", "sub_module")
            .distinct()
        )

    if not screens.exists():
        return {"rbac_sidebar_groups": [_default_dashboard_screen(role_code, user)]}

    grouped = OrderedDict()
    for screen in screens:
        if not screen.module:
            continue
            
        module_name = screen.module.module
        grouped.setdefault(module_name, {"screens": [], "sub_modules": OrderedDict()})
        
        screen_data = {
            "name": screen.screen_name,
            "href": _href_for_screen(screen),
            "url_name": screen.screen_url.split(":")[-1],
            "is_active": _is_active_screen(request, screen),
            "icon": screen.icon,
        }
        
        if screen.sub_module:
            sub_name = screen.sub_module.submodule_name
            grouped[module_name]["sub_modules"].setdefault(sub_name, [])
            grouped[module_name]["sub_modules"][sub_name].append(screen_data)
        else:
            grouped[module_name]["screens"].append(screen_data)

    if user.is_superuser or role_code == "admin":
        management_key = next((k for k in grouped.keys() if k.upper() == "MANAGEMENT"), "Management")
        management = grouped.setdefault(management_key, {"screens": [], "sub_modules": OrderedDict()})
        existing_names = {s["name"] for s in management["screens"]}
        for sub_screens in management["sub_modules"].values():
            existing_names.update(s["name"] for s in sub_screens)
        if "Request Management" not in existing_names:
            management["screens"].append({
                "name": "Request Management",
                "href": reverse("dashboard:request_log"),
                "url_name": "request_log",
                "is_active": request.resolver_match and request.resolver_match.url_name in {"request_log", "approve_profile_request", "reject_profile_request"},
                "icon": "fas fa-file-circle-check",
            })


    # Convert to list for template
    rbac_sidebar_groups = []
    for module_name, data in grouped.items():
        sub_mods_list = [{"name": sub_name, "screens": sub_screens} for sub_name, sub_screens in data["sub_modules"].items()]
        rbac_sidebar_groups.append({
            "module": module_name,
            "screens": data["screens"],
            "sub_modules": sub_mods_list
        })

    return {
        "rbac_sidebar_groups": rbac_sidebar_groups,
        "rbac_role_code": role_code,
    }
