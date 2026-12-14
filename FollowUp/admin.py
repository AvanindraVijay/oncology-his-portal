from django.contrib import admin

from .models import (
    FollowupVisitForm,
    PatientFollowUpDocument
)

@admin.register(FollowupVisitForm)
class FollowupVisitFormAdmin(admin.ModelAdmin):
    list_display = ["submitted_by", "patient", "visit_no", "date_of_followup", "visit_type"]
    search_fields = ["patient__full_name"]

@admin.register(PatientFollowUpDocument)
class PatientFollowUpDocumentAdmin(admin.ModelAdmin):
    list_display = ["visit", "category", "original_name", "uploaded_at"]
    list_filter = ["category", "uploaded_at"]
    search_fields = ["original_name", "visit__patient__full_name"]
