from django.conf import settings
from django.db import models
from django.utils.text import slugify


class RoleMaster(models.Model):
    role = models.CharField(max_length=50, unique=True)
    status = models.BooleanField(default=True)

    class Meta:
        db_table = "role_master"
        ordering = ["role"]

    def __str__(self):
        return self.role

    def save(self, *args, **kwargs):
        self.role = slugify(self.role)
        super().save(*args, **kwargs)

    def departments_display(self):
        from accounts.models import Role

        account_role = Role.objects.filter(code=self.role).first()
        if not account_role:
            return "-"
        names = account_role.departments.order_by("name").values_list(
            "name", flat=True
        )
        return ", ".join(names) or "-"

    departments_display.short_description = "Departments"


class UserRoleMapping(models.Model):
    role = models.ForeignKey(
        RoleMaster,
        on_delete=models.CASCADE,
        db_column="roleid",
        related_name="user_mappings",
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        db_column="user_id",
        related_name="rbac_role_mapping",
    )

    class Meta:
        db_table = "user_role_mapping"

    def __str__(self):
        return f"{self.user} - {self.role}"


class ModuleMaster(models.Model):
    module = models.CharField(max_length=100, unique=True)
    status = models.BooleanField(default=True)
    icon = models.CharField(max_length=50, null=True, blank=True, default="fas fa-circle")

    class Meta:
        db_table = "module_master"
        ordering = ["module"]

    def __str__(self):
        return self.module


class SubModuleMaster(models.Model):
    module = models.ForeignKey(
        ModuleMaster,
        on_delete=models.CASCADE,
        db_column="module_id",
        related_name="submodules",
    )
    submodule_name = models.CharField(max_length=100)
    status = models.BooleanField(default=True)
    icon = models.CharField(max_length=50, null=True, blank=True, default="fas fa-circle")

    class Meta:
        db_table = "sub_module_master"
        ordering = ["module__module", "submodule_name"]
        unique_together = ("module", "submodule_name")

    def __str__(self):
        return f"{self.module} - {self.submodule_name}"


class ScreenMaster(models.Model):
    module = models.ForeignKey(
        ModuleMaster,
        on_delete=models.CASCADE,
        db_column="module_id",
        related_name="screens",
        null=True,
        blank=True,
    )
    sub_module = models.ForeignKey(
        SubModuleMaster,
        on_delete=models.CASCADE,
        db_column="sub_module_id",
        related_name="screens",
        null=True,
        blank=True,
    )
    screen_name = models.CharField(max_length=100)
    screen_url = models.CharField(max_length=150)
    icon = models.CharField(max_length=50, default="fas fa-circle")
    status = models.BooleanField(default=True)

    class Meta:
        db_table = "screen_master"
        ordering = [
            "module__module",
            "sub_module__submodule_name",
            "screen_name",
        ]
        unique_together = ("module", "sub_module", "screen_name")

    def __str__(self):
        return self.screen_name

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.sub_module is None:
            existing = ScreenMaster.objects.filter(
                module=self.module, 
                sub_module__isnull=True, 
                screen_name=self.screen_name
            )
            if self.pk:
                existing = existing.exclude(pk=self.pk)
            
            if existing.exists():
                raise ValidationError(f"Screen '{self.screen_name}' already exists in module '{self.module}' without a sub-module.")
        super().clean()
        
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class AccessControlMaster(models.Model):
    role = models.ForeignKey(
        RoleMaster,
        on_delete=models.CASCADE,
        db_column="role_id",
        related_name="access_controls",
    )
    screen = models.ForeignKey(
        ScreenMaster,
        on_delete=models.CASCADE,
        db_column="screen_id",
        related_name="access_controls",
    )

    class Meta:
        db_table = "access_control_master"
        unique_together = ("role", "screen")
        ordering = ["role__role", "screen__module__module", "screen__screen_name"]

    def __str__(self):
        return f"{self.role} -> {self.screen}"


DEFAULT_RBAC_ROLES = {
    "admin": "Admin",
    "doctor": "Doctor",
    "resident": "Resident",
    "receptionist": "Receptionist",
}

DEFAULT_RBAC_SCREENS = [
    ("Main Menu", "Dashboard", "Admin Dashboard", "dashboard:admin_home", "fas fa-user-shield"),
    ("Main Menu", "Dashboard", "Doctor Dashboard", "dashboard:doctor_dashboard", "fas fa-user-md"),
    ("Main Menu", "Dashboard", "Receptionist Dashboard", "dashboard:receptionist_dashboard", "fas fa-user-nurse"),
    ("Main Menu", "Dashboard", "Resident Home", "dashboard:resident_home", "fas fa-user"),
    (
        "Registry Entry",
        None,
        "Register New Patient",
        "patient-registry:registration",
        "fas fa-user-plus"
    ),
    ("Registry Entry", None, "Cancer Registry Form", "core_from:core_form", "fas fa-file-medical"),
    ("Registry Entry", None, "Appointed Patients", "dashboard:all_appointed_patients", "fas fa-calendar-check"),
    ("Registry Entry", "All Patients", "All Patients", "dashboard:all_patients", "fas fa-users"),
    ("Treatments", "Day Care", "Day Care", "day_care:drug_administration", "fas fa-procedures"),
    (
        "Management",
        "Staff Management",
        "Staff Management",
        "dashboard:admin_home",
        "fas fa-users-cog"
    ),
    (
        "Management",
        "Request Management",
        "Request Management",
        "dashboard:request_log",
        "fas fa-file-circle-check"
    ),
    ("Setting", "Role Master", "Role Master", "/rbac/roles/", "fas fa-user-tag"),
    ("Setting", "Module Master", "Module Master", "/rbac/modules/", "fas fa-layer-group"),
    ("Setting", "Sub-Module Master", "Sub-Module Master", "/rbac/submodules/", "fas fa-puzzle-piece"),
    ("Setting", "Screen Master", "Screen Master", "/rbac/screens/", "fas fa-desktop"),
    ("Setting", "Dropdown Masters", "Dropdown Masters", "rbac:dropdown_master", "fas fa-layer-group"),
    ("Setting", "Access Control", "Access Control", "rbac:access_control", "fas fa-key"),
]

class TemporaryRoleDelegation(models.Model):
    delegated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="delegated_roles_given"
    )
    delegated_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="delegated_roles_received"
    )
    role = models.ForeignKey(
        RoleMaster,
        on_delete=models.CASCADE,
        related_name="temporary_delegations"
    )
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "temporary_role_delegation"
        ordering = ["-start_time"]

    def __str__(self):
        return f"{self.delegated_by} -> {self.delegated_to} ({self.role})"
        
    @property
    def is_expired(self):
        from django.utils import timezone
        return timezone.now() >= self.end_time

DEFAULT_RBAC_ACCESS = {
    "doctor": ["Doctor Dashboard", "Register New Patient", "Cancer Registry Form", "Appointed Patients", "All Patients", "Day Care"],
    "resident": ["Resident Home", "Register New Patient", "Cancer Registry Form", "Appointed Patients", "All Patients", "Day Care"],
    "receptionist": ["Receptionist Dashboard", "Cancer Registry Form", "All Patients"],
    "admin": [
        "Admin Dashboard",
        "Staff Management",
        "Request Management",
        "Role Master",
        "Module Master",
        "Sub-Module Master",
        "Screen Master",
        "Dropdown Masters",
        "Access Control",
    ],
}

LEGACY_SCREEN_URL_FIXES = {
    "chemo_chart": "chemo_chart:index",
    "daycare": "day_care:drug_administration",
    "followup": "followup:followup_form",
    "patient-dashboard": "dashboard:patient_dashboard",
}


def _named_project_urls():
    """Return every named non-admin URL configured in the project."""
    from django.urls import URLPattern, URLResolver, get_resolver

    discovered = {}

    def walk(patterns, namespaces=()):
        for pattern in patterns:
            if isinstance(pattern, URLResolver):
                namespace = pattern.namespace
                next_namespaces = namespaces + ((namespace,) if namespace else ())
                walk(pattern.url_patterns, next_namespaces)
                continue

            if not isinstance(pattern, URLPattern) or not pattern.name:
                continue

            url_name = ":".join((*namespaces, pattern.name))
            if url_name.startswith("admin:"):
                continue

            discovered[url_name] = pattern.name.replace("_", " ").replace("-", " ").title()

    walk(get_resolver().url_patterns)
    return discovered


def sync_screen_master_urls():
    """Add missing named project URLs as independent Screen Master entries."""
    for screen_name, url_name in LEGACY_SCREEN_URL_FIXES.items():
        ScreenMaster.objects.filter(screen_name=screen_name).update(
            screen_url=url_name,
            status=True,
        )
    # Automatically add missing project URLs to a "Discovered" module
    discovered_urls = _named_project_urls()
    if not discovered_urls:
        return
        
    discovered_module, _ = ModuleMaster.objects.get_or_create(module="Discovered Screens", defaults={"status": False})
    
    existing_urls = set(ScreenMaster.objects.values_list('screen_url', flat=True))
    for url, screen_name in discovered_urls.items():
        if url not in existing_urls:
            # We don't use clean here because it might fail if there are duplicates from before.
            # Just create it to make it discoverable.
            ScreenMaster.objects.get_or_create(
                module=discovered_module,
                screen_name=screen_name,
                defaults={"screen_url": url, "status": False}
            )


def ensure_default_rbac_data():
    """Create or repair the default RBAC sidebar configuration."""
    from accounts.models import Role

    for code, label in DEFAULT_RBAC_ROLES.items():
        Role.objects.get_or_create(code=code, defaults={"label": label})
        role, _ = RoleMaster.objects.get_or_create(role=code)
        if not role.status:
            role.status = True
            role.save(update_fields=["status"])

    screens = {}
    for module_name, submodule_name, screen_name, screen_url, icon in DEFAULT_RBAC_SCREENS:
        module, _ = ModuleMaster.objects.get_or_create(
            module=module_name,
            defaults={"status": True},
        )
        if not module.status:
            module.status = True
            module.save(update_fields=["status"])

        submodule = None
        if submodule_name:
            submodule, _ = SubModuleMaster.objects.get_or_create(
                module=module,
                submodule_name=submodule_name,
                defaults={"status": True},
            )
            if not submodule.status:
                submodule.status = True
                submodule.save(update_fields=["status"])

        screen, _ = ScreenMaster.objects.update_or_create(
            module=module,
            sub_module=submodule,
            screen_name=screen_name,
            defaults={"screen_url": screen_url, "icon": icon, "status": True},
        )
        screens[screen_name] = screen

    for role_code, screen_names in DEFAULT_RBAC_ACCESS.items():
        role = RoleMaster.objects.get(role=role_code)
        for screen_name in screen_names:
            AccessControlMaster.objects.get_or_create(
                role=role,
                screen=screens[screen_name],
            )

    sync_screen_master_urls()
