from django.contrib import admin

from .models import ChemoLoadProtocol


@admin.register(ChemoLoadProtocol)
class ChemoLoadProtocolAdmin(admin.ModelAdmin):
    list_display = ("label", "tumour_label", "frequency")
    search_fields = ("label", "tumour_label", "code")
    list_filter = ("tumour_label",)
