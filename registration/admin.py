from django.contrib import admin
from .models import (
    DemographicRegistrationForm,
    PatientProblem,
    ClinicalRegistrationForm,
    ClinicalDocument,
    LabsRegistrationForm,
    TreatmentRegistrationForm,
    FollowUpRegistrationForm,
    PatientHabit,
    PatientCoMorbidity,
)

@admin.register(DemographicRegistrationForm)
class DemographicRegistrationFormAdmin(admin.ModelAdmin):
    list_display = ("patient_fullname", "hospital_reg_no", "institute", "created_by", "updated_by", "created_at", "updated_at")
    search_fields = ("patient_fullname", "hospital_reg_no", "institute")
    list_filter = ("created_at", "updated_at", "sex", "marital_status")

@admin.register(PatientProblem)
class PatientProblemAdmin(admin.ModelAdmin):
    list_display = ("demographics", "name", "status", "date")
    search_fields = ("name", "demographics__patient_fullname")
    list_filter = ("status", "date")

@admin.register(ClinicalRegistrationForm)
class ClinicalRegistrationFormAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "hospital_reg_no", "primary_diagnosis", "created_by", "updated_by", "created_at", "updated_at")
    search_fields = ("core_form__full_name", "primary_diagnosis")
    list_filter = ("created_at", "updated_at", "clinical_stage", "ecog_ps")

@admin.register(ClinicalDocument)
class ClinicalDocumentAdmin(admin.ModelAdmin):
    list_display = ("clinical_form", "doc_type", "original_filename", "uploaded_at")
    search_fields = ("original_filename", "clinical_form__core_form__full_name")
    list_filter = ("doc_type", "uploaded_at")

@admin.register(LabsRegistrationForm)
class LabsRegistrationFormAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "hospital_reg_no", "histology", "grade", "created_by", "updated_by", "created_at", "updated_at")
    search_fields = ("core_form__full_name", "histology")
    list_filter = ("created_at", "updated_at", "grade", "msi_status")

@admin.register(TreatmentRegistrationForm)
class TreatmentRegistrationFormAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "hospital_reg_no", "surgery", "radiation_given", "created_by", "updated_by", "created_at", "updated_at")
    search_fields = ("core_form__full_name",)
    list_filter = ("created_at", "updated_at", "surgery", "radiation_given", "line_of_therapy")

@admin.register(FollowUpRegistrationForm)
class FollowUpRegistrationFormAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "hospital_reg_no", "date_first_followup", "followup_frequency", "created_by", "updated_by", "created_at", "updated_at")
    search_fields = ("core_form__full_name",)
    list_filter = ("created_at", "updated_at", "followup_frequency")

@admin.register(PatientHabit)
class PatientHabitAdmin(admin.ModelAdmin):
    list_display = ("demographics", "habit", "habit_option", "duration_months")
    search_fields = ("demographics__patient_fullname", "habit__label")
    list_filter = ("habit", "habit_option")

@admin.register(PatientCoMorbidity)
class PatientCoMorbidityAdmin(admin.ModelAdmin):
    list_display = ("demographics", "co_morbidity", "co_morbidity_option", "duration_months")
    search_fields = ("demographics__patient_fullname", "co_morbidity__label")
    list_filter = ("co_morbidity", "co_morbidity_option")
