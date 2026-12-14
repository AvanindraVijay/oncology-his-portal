from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ProfileChangeRequest, UserSettings


class CustomUserAdmin(UserAdmin):


    # ---------------- LIST PAGE (table view) ----------------
    list_display = (
        "username",
        "email",
        "role",
        "department",
        "is_approved",
        "is_staff",
        "is_superuser",
    )

    list_filter = (
        "role",
        "department",
        "is_approved",
        "is_staff",
        "is_superuser",
    )


    fieldsets = UserAdmin.fieldsets + (
        ("Hospital Information", {
            "fields": ("role", "department", "is_approved"),
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Hospital Information", {
            "fields": ("role", "department", "is_approved"),
        }),
    )

@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'theme', 'language', 'date_format', 'time_format')
    list_filter = ('theme', 'language', 'date_format', 'time_format')
    search_fields = ('user__username', 'user__email')

@admin.register(ProfileChangeRequest)
class ProfileChangeRequestAdmin(admin.ModelAdmin):
    list_display = ('user', 'request_type', 'status', 'created_at', 'resolved_at', 'resolved_by')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'user__email', 'first_name', 'last_name', 'mobile_number')
    readonly_fields = ('created_at', 'resolved_at', 'resolved_by')

# Register the model with our custom Admin settings
admin.site.register(CustomUser, CustomUserAdmin)