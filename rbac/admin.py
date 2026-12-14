from django.contrib import admin

from .models import (
    AccessControlMaster,
    ModuleMaster,
    RoleMaster,
    ScreenMaster,
    SubModuleMaster,
    UserRoleMapping,
)


@admin.register(RoleMaster)
class RoleMasterAdmin(admin.ModelAdmin):
    list_display = ("id", "role", "status")
    list_filter = ("status",)
    search_fields = ("role",)


@admin.register(UserRoleMapping)
class UserRoleMappingAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "role")
    list_select_related = ("user", "role")
    search_fields = ("user__email", "user__username", "role__role")


@admin.register(ModuleMaster)
class ModuleMasterAdmin(admin.ModelAdmin):
    list_display = ("id", "module", "status")
    list_filter = ("status",)
    search_fields = ("module",)


@admin.register(SubModuleMaster)
class SubModuleMasterAdmin(admin.ModelAdmin):
    list_display = ("id", "module", "submodule_name", "status")
    list_filter = ("module", "status")
    list_select_related = ("module",)
    search_fields = ("submodule_name", "module__module")


@admin.register(ScreenMaster)
class ScreenMasterAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "module",
        "sub_module",
        "screen_name",
        "screen_url",
        "status",
    )
    list_filter = ("module", "sub_module", "status")
    list_select_related = ("module", "sub_module")
    search_fields = ("screen_name", "screen_url")


@admin.register(AccessControlMaster)
class AccessControlMasterAdmin(admin.ModelAdmin):
    list_display = ("id", "role", "screen")
    list_filter = ("role", "screen__module")
    list_select_related = ("role", "screen")
    search_fields = ("role__role", "screen__screen_name")
