from django.contrib import admin
from .models import Surgery

@admin.register(Surgery)
class SurgeryAdmin(admin.ModelAdmin):
    list_display = ("patient", "surgery_name", "surgery_date", "submitted_by", "submitted_at")
    search_fields = ("patient__full_name", "surgery_name", "surgeon_name")
    list_filter = ("surgery_date", "submitted_at", "asa_grade")
