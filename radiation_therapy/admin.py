from django.contrib import admin
from .models import RadiationTherapy, RTOrganAtRisk, RTWeeklyToxicity, RTBrachytherapyFraction

class RTOrganAtRiskInline(admin.TabularInline):
    model = RTOrganAtRisk
    extra = 0

class RTWeeklyToxicityInline(admin.TabularInline):
    model = RTWeeklyToxicity
    extra = 0

class RTBrachytherapyFractionInline(admin.TabularInline):
    model = RTBrachytherapyFraction
    extra = 0

@admin.register(RadiationTherapy)
class RadiationTherapyAdmin(admin.ModelAdmin):
    list_display = ('rt_number', 'patient', 'protocol', 'technique', 'treatment_start_date', 'treatment_end_date', 'submitted_by')
    search_fields = ('rt_number', 'patient__first_name', 'patient__last_name', 'patient__hbcr_no', 'technique')
    list_filter = ('protocol', 'technique', 'treatment_start_date')
    inlines = [RTOrganAtRiskInline, RTWeeklyToxicityInline, RTBrachytherapyFractionInline]
