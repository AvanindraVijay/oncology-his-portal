from django.contrib import admin
from .models import Unit, Route, DayCareAdmission, DayCareChemo


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'code')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'code')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'description')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class DayCareChemoInline(admin.TabularInline):
    """Inline admin for DayCareChemo within DayCareAdmission"""
    model = DayCareChemo
    extra = 1
    fields = ('chemo_name', 'chemo_dose', 'chemo_unit', 'chemo_qty', 'chemo_admin', 'chemo_freq', 'sequence_order')
    ordering = ('sequence_order',)


@admin.register(DayCareAdmission)
class DayCareAdmissionAdmin(admin.ModelAdmin):
    list_display = ('get_patient_name', 'admission_date', 'attending_doctor', 'bed', 'get_drugs_count', 'created_at')
    list_filter = ('admission_date', 'attending_doctor', 'created_at')
    search_fields = ('patient__full_name', 'patient__hbcr_no', 'attending_doctor', 'bed')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [DayCareChemoInline]
    
    fieldsets = (
        ('Patient Information', {
            'fields': ('patient', 'admission_date')
        }),
        ('Administration Details', {
            'fields': ('attending_doctor', 'bed', 'cycle_note')
        }),
        ('Notes', {
            'fields': ('remarks',)
        }),
        ('Audit', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_patient_name(self, obj):
        return obj.patient.full_name
    get_patient_name.short_description = 'Patient'
    
    def get_drugs_count(self, obj):
        return obj.chemo_drugs.count()
    get_drugs_count.short_description = 'Drugs'


@admin.register(DayCareChemo)
class DayCareChemoAdmin(admin.ModelAdmin):
    list_display = ('chemo_name', 'get_patient', 'chemo_dose', 'chemo_unit', 'chemo_admin', 'sequence_order')
    list_filter = ('chemo_unit', 'chemo_admin', 'created_at')
    search_fields = ('chemo_name', 'admission__patient__full_name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Drug Information', {
            'fields': ('admission', 'chemo_name', 'chemo_dose', 'chemo_unit', 'chemo_qty')
        }),
        ('Administration', {
            'fields': ('chemo_admin', 'chemo_freq')
        }),
        ('Order', {
            'fields': ('sequence_order',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_patient(self, obj):
        return obj.admission.patient.full_name
    get_patient.short_description = 'Patient'
