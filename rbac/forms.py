from django import forms
from django.utils.text import slugify

from accounts.models import Department, Role

from .models import (
    AccessControlMaster,
    ModuleMaster,
    RoleMaster,
    ScreenMaster,
    SubModuleMaster,
)


class RoleMasterForm(forms.ModelForm):
    departments = forms.ModelMultipleChoiceField(
        queryset=Department.objects.all().order_by("name"),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        help_text="Optional. Leave blank if this role does not require a department.",
    )

    class Meta:
        model = RoleMaster
        fields = ["role", "departments", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            account_role = Role.objects.filter(code=self.instance.role).first()
            if account_role:
                self.fields["departments"].initial = account_role.departments.all()

    def clean_role(self):
        role = slugify(self.cleaned_data["role"])
        if not role:
            raise forms.ValidationError("Enter a valid role.")
        if len(role) > Role._meta.get_field("code").max_length:
            raise forms.ValidationError("Role name is too long.")
        return role

    def save(self, commit=True):
        role_master = super().save(commit=commit)
        if commit:
            account_role, _ = Role.objects.update_or_create(
                code=role_master.role,
                defaults={"label": role_master.role.replace("-", " ").title()},
            )
            account_role.departments.set(self.cleaned_data["departments"])
        return role_master


class ModuleMasterForm(forms.ModelForm):
    class Meta:
        model = ModuleMaster
        fields = ["module", "status"]


class SubModuleMasterForm(forms.ModelForm):
    class Meta:
        model = SubModuleMaster
        fields = ["module", "submodule_name", "status"]


class ScreenMasterForm(forms.ModelForm):
    class Meta:
        model = ScreenMaster
        fields = [
            "module",
            "sub_module",
            "screen_name",
            "screen_url",
            "icon",
            "status",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Predefined common icons
        defaults = [
            ('fas fa-circle', 'Circle'),
            ('fas fa-user-shield', 'User Shield'),
            ('fas fa-user-md', 'Doctor'),
            ('fas fa-user-nurse', 'Nurse'),
            ('fas fa-user', 'User'),
            ('fas fa-user-plus', 'Add User'),
            ('fas fa-file-medical', 'Medical File'),
            ('fas fa-users', 'Users'),
            ('fas fa-procedures', 'Procedures'),
            ('fas fa-users-cog', 'Users Settings'),
            ('fas fa-user-tag', 'User Tag'),
            ('fas fa-layer-group', 'Layer Group'),
            ('fas fa-puzzle-piece', 'Puzzle Piece'),
            ('fas fa-desktop', 'Desktop'),
            ('fas fa-key', 'Key'),
            ('fas fa-chart-pie', 'Chart Pie'),
            ('fas fa-folder', 'Folder'),
        ]
        
        icon_choices = set()
        for icon, name in defaults:
            icon_choices.add((icon, f"{name} ({icon})"))
            
        try:
            # Add any other existing icons from the DB
            existing_icons = ScreenMaster.objects.values_list('icon', flat=True).distinct()
            default_icons_set = {icon for icon, _ in defaults}
            for icon in existing_icons:
                if icon and icon not in default_icons_set:
                    # Clean up the name a bit
                    heading = icon.replace("fas fa-", "").replace("-", " ").title()
                    icon_choices.add((icon, f"{heading} ({icon})"))
        except Exception:
            pass # In case table doesn't exist yet during migrations
            
        sorted_choices = sorted(list(icon_choices), key=lambda x: x[1])
        
        self.fields['icon'] = forms.ChoiceField(
            choices=sorted_choices,
            required=False,
            initial="fas fa-circle",
            widget=forms.Select(attrs={'class': 'form-select'})
        )


class AccessControlForm(forms.Form):
    role = forms.ModelChoiceField(queryset=RoleMaster.objects.filter(status=True))
    screens = forms.ModelMultipleChoiceField(
        queryset=ScreenMaster.objects.filter(status=True).select_related(
            "module", "sub_module"
        ),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )


class AccessControlMasterForm(forms.ModelForm):
    class Meta:
        model = AccessControlMaster
        fields = ["role", "screen"]


def _apply_bootstrap_widgets(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.CheckboxSelectMultiple):
            field.widget.attrs.pop("class", None)
            continue
        css_class = "form-check-input" if isinstance(
            field.widget, forms.CheckboxInput
        ) else "form-select" if isinstance(
            field.widget, forms.Select
        ) else "form-control"
        existing = field.widget.attrs.get("class", "")
        field.widget.attrs["class"] = f"{existing} {css_class}".strip()


for form_class in (
    RoleMasterForm,
    ModuleMasterForm,
    SubModuleMasterForm,
    ScreenMasterForm,
    AccessControlMasterForm,
):
    original_init = form_class.__init__

    def __init__(self, *args, _original_init=original_init, **kwargs):
        _original_init(self, *args, **kwargs)
        _apply_bootstrap_widgets(self)

    form_class.__init__ = __init__
