from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import (
    AccessControlForm,
    ModuleMasterForm,
    RoleMasterForm,
    ScreenMasterForm,
    SubModuleMasterForm,
)
from .models import (
    AccessControlMaster,
    ModuleMaster,
    RoleMaster,
    ScreenMaster,
    SubModuleMaster,
)
from master.models import ICDOTopography, ICDOMorphology, ChemoLoadProtocol
from master.forms import ICDOTopographyForm, ICDOMorphologyForm, ChemoLoadProtocolForm


def is_admin(user):
    return user.is_authenticated and (
        user.is_superuser or (user.role and user.role.code == "admin")
    )


MASTER_CONFIG = {
    "roles": {
        "model": RoleMaster,
        "form": RoleMasterForm,
        "title": "Role Master",
        "columns": ["role", "departments_display", "status"],
    },
    "modules": {
        "model": ModuleMaster,
        "form": ModuleMasterForm,
        "title": "Module Master",
        "columns": ["module", "status"],
    },
    "submodules": {
        "model": SubModuleMaster,
        "form": SubModuleMasterForm,
        "title": "Sub-Module Master",
        "columns": ["module", "submodule_name", "status"],
    },
    "screens": {
        "model": ScreenMaster,
        "form": ScreenMasterForm,
        "title": "Screen Master",
        "columns": [
            "module",
            "sub_module",
            "screen_name",
            "screen_url",
            "status",
        ],
    },
}


@login_required
@user_passes_test(is_admin)
def rbac_home(request):
    return redirect("rbac:master_list", master_type="roles")


@login_required
@user_passes_test(is_admin)
def master_list(request, master_type):
    config = MASTER_CONFIG.get(master_type)
    if not config:
        raise Http404("RBAC master not found")
    
    edit_id = request.GET.get("edit_id")
    edit_obj = None
    if edit_id:
        edit_obj = get_object_or_404(config["model"], pk=edit_id)

    form = config["form"](request.POST or None, instance=edit_obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        msg = f"{config['title']} updated." if edit_obj else f"{config['title']} saved."
        messages.success(request, msg)
        return redirect("rbac:master_list", master_type=master_type)

    queryset = config["model"].objects.all()
    if master_type in {"submodules", "screens"}:
        queryset = queryset.select_related("module")
    if master_type == "screens":
        queryset = queryset.select_related("module", "sub_module")

    context = {
        "master_type": master_type,
        "title": config["title"],
        "columns": config["columns"],
        "objects": queryset,
        "form": form,
        "edit_obj": edit_obj,
    }
    
    if master_type == "screens":
        import json
        mapping = {sm.id: sm.module_id for sm in SubModuleMaster.objects.all()}
        context["submodule_mapping_json"] = json.dumps(mapping)

    return render(request, "rbac/master_list.html", context)


@login_required
@user_passes_test(is_admin)
def master_update(request, master_type, pk):
    config = MASTER_CONFIG.get(master_type)
    if not config:
        raise Http404("RBAC master not found")
    obj = get_object_or_404(config["model"], pk=pk)
    form = config["form"](request.POST or None, instance=obj)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{config['title']} updated.")
        return redirect("rbac:master_list", master_type=master_type)

    context = {"form": form, "title": f"Edit {config['title']}", "master_type": master_type}
    
    if master_type == "screens":
        import json
        mapping = {sm.id: sm.module_id for sm in SubModuleMaster.objects.all()}
        context["submodule_mapping_json"] = json.dumps(mapping)

    return render(request, "rbac/master_form.html", context)


@login_required
@user_passes_test(is_admin)
def master_delete(request, master_type, pk):
    config = MASTER_CONFIG.get(master_type)
    if not config:
        raise Http404("RBAC master not found")
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, f"{config['title']} entry deleted.")
    return redirect("rbac:master_list", master_type=master_type)


@login_required
@user_passes_test(is_admin)
def dropdown_master(request):
    edit_id = request.GET.get("edit_id") or request.POST.get("edit_id")
    edit_master_type = request.GET.get("master_type") or request.POST.get("master_type")
    
    if request.method == "POST":
        master_type = request.POST.get("master_type")
        instance = None
        
        if edit_id and edit_master_type == master_type:
            if master_type == "icd_topography":
                instance = get_object_or_404(ICDOTopography, pk=edit_id)
            elif master_type == "icd_morphology":
                instance = get_object_or_404(ICDOMorphology, pk=edit_id)
            elif master_type == "chemo_protocols":
                instance = get_object_or_404(ChemoLoadProtocol, pk=edit_id)
                
        if master_type == "icd_topography":
            form = ICDOTopographyForm(request.POST, instance=instance)
        elif master_type == "icd_morphology":
            form = ICDOMorphologyForm(request.POST, instance=instance)
        elif master_type == "chemo_protocols":
            form = ChemoLoadProtocolForm(request.POST, instance=instance)
        else:
            raise Http404("Unknown master type")

        if form.is_valid():
            form.save()
            messages.success(request, "Entry saved successfully.")
        else:
            messages.error(request, "Failed to save entry. Please check the form data.")
            
        return redirect(f"{reverse('rbac:dropdown_master')}?active={master_type}")

    # For GET requests, prepopulate the form if editing
    context = {
        "icd_topography_form": ICDOTopographyForm(instance=get_object_or_404(ICDOTopography, pk=edit_id) if edit_id and edit_master_type == "icd_topography" else None),
        "icd_morphology_form": ICDOMorphologyForm(instance=get_object_or_404(ICDOMorphology, pk=edit_id) if edit_id and edit_master_type == "icd_morphology" else None),
        "chemo_protocols_form": ChemoLoadProtocolForm(instance=get_object_or_404(ChemoLoadProtocol, pk=edit_id) if edit_id and edit_master_type == "chemo_protocols" else None),
        "icd_topography_list": ICDOTopography.objects.all(),
        "icd_morphology_list": ICDOMorphology.objects.all(),
        "chemo_protocols_list": ChemoLoadProtocol.objects.all(),
        "active_tab": request.GET.get("active", edit_master_type or "icd_topography"),
        "edit_id": edit_id,
        "edit_master_type": edit_master_type,
    }
    return render(request, "rbac/dropdown_master.html", context)


@login_required
@user_passes_test(is_admin)
def dropdown_master_delete(request, master_type, pk):
    if request.method == "POST":
        if master_type == "icd_topography":
            obj = get_object_or_404(ICDOTopography, pk=pk)
        elif master_type == "icd_morphology":
            obj = get_object_or_404(ICDOMorphology, pk=pk)
        elif master_type == "chemo_protocols":
            obj = get_object_or_404(ChemoLoadProtocol, pk=pk)
        else:
            raise Http404("Unknown master type")
            
        obj.delete()
        messages.success(request, "Entry deleted successfully.")
        return redirect(f"{reverse('rbac:dropdown_master')}?active={master_type}")
    return redirect("rbac:dropdown_master")


@login_required
@user_passes_test(is_admin)
def access_control(request):
    selected_role = None
    initial = {}
    role_id = request.POST.get("role") or request.GET.get("role")

    if role_id:
        selected_role = get_object_or_404(RoleMaster, pk=role_id)
        initial = {
            "role": selected_role,
            "screens": ScreenMaster.objects.filter(
                access_controls__role=selected_role
            ),
        }

    form = AccessControlForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        selected_role = form.cleaned_data["role"]
        screens = form.cleaned_data["screens"]
        with transaction.atomic():
            AccessControlMaster.objects.filter(role=selected_role).delete()
            AccessControlMaster.objects.bulk_create(
                [
                    AccessControlMaster(role=selected_role, screen=screen)
                    for screen in screens
                ],
                ignore_conflicts=True,
            )
        messages.success(request, f"Access updated for {selected_role.role}.")
        return redirect("rbac:access_control")

    access_rows_qs = (
        AccessControlMaster.objects.select_related(
            "role", "screen", "screen__module", "screen__sub_module"
        )
        .all()
        .order_by("role__role", "screen__module__module", "screen__screen_name")
    )

    grouped_access_rows = []
    grouping_dict = {}
    
    for row in access_rows_qs:
        module_id = row.screen.module.id if row.screen.module else None
        key = (row.role.id, module_id)
        if key not in grouping_dict:
            grouping_dict[key] = {
                'role': row.role,
                'module': row.screen.module,
                'sub_modules': set(),
                'screens': []
            }
        
        if row.screen.sub_module:
            grouping_dict[key]['sub_modules'].add(row.screen.sub_module.submodule_name)
        
        grouping_dict[key]['screens'].append(row.screen.screen_name)
    
    for key, data in grouping_dict.items():
        sub_modules_str = ", ".join(sorted(data['sub_modules'])) if data['sub_modules'] else "-"
        screens_str = ", ".join(data['screens'])
        grouped_access_rows.append({
            'role': data['role'],
            'module': data['module'],
            'sub_modules_str': sub_modules_str,
            'screens_str': screens_str,
        })
    
    grouped_access_rows.sort(key=lambda x: (
        x['role'].role if x['role'] else "", 
        x['module'].module if x['module'] else ""
    ))
    
    all_screens = ScreenMaster.objects.filter(status=True).select_related("module", "sub_module").order_by("module__module", "sub_module__submodule_name", "screen_name")
    grouped_screens = {}
    for screen in all_screens:
        mod = screen.module
        submod = screen.sub_module
        if mod not in grouped_screens:
            grouped_screens[mod] = {}
        if submod not in grouped_screens[mod]:
            grouped_screens[mod][submod] = []
        grouped_screens[mod][submod].append(screen)

    # For pre-checking boxes in the template
    selected_screen_ids = []
    if selected_role and 'screens' in initial:
        selected_screen_ids = list(initial['screens'].values_list('id', flat=True))

    return render(
        request,
        "rbac/access_control.html",
        {
            "form": form,
            "access_rows": grouped_access_rows,
            "selected_role": selected_role,
            "grouped_screens": grouped_screens,
            "selected_screen_ids": selected_screen_ids,
        },
    )

@login_required
@user_passes_test(is_admin)
def access_control_delete(request):
    if request.method == "POST":
        role_id = request.POST.get("role_id")
        module_id = request.POST.get("module_id")
        
        if role_id:
            qs = AccessControlMaster.objects.filter(role_id=role_id)
            if module_id:
                qs = qs.filter(screen__module_id=module_id)
            else:
                qs = qs.filter(screen__module__isnull=True)
            
            qs.delete()
            messages.success(request, "Access control entry deleted successfully.")
            
    return redirect("rbac:access_control")
