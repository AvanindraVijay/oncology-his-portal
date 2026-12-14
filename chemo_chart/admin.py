from django.contrib import admin

from .models import ChemoChartDrug, ChemoChartMaster


class ChemoChartDrugInline(admin.TabularInline):
    model = ChemoChartDrug
    extra = 1
    fields = ('row_index', 'name', 'dose_m2', 'calculated_dose', 'diluent', 'admin', 'freq')


@admin.register(ChemoChartMaster)
class ChemoChartMasterAdmin(admin.ModelAdmin):
    list_display = ('patient', 'protocol_name', 'administration_date', 'created_at')
    search_fields = ('patient__first_name', 'patient__hospital_reg', 'protocol_name__label')
    list_filter = ('administration_date', 'protocol_tumour')
    inlines = [ChemoChartDrugInline]
