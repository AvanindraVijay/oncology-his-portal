from django.contrib import admin
from core_from.models import PatientCoreForm

@admin.register(PatientCoreForm)
class PatientCoreFormAdmin(admin.ModelAdmin):
    list_display = ['created_by', 'updated_by', 'hbcr_no', 'created_at', 'updated_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['hbcr_no']