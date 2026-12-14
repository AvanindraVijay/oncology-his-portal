from django.urls import path
from . import views
from .views import chemotherapy_form_view

app_name = 'chemo_chart'

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path("patient/form/", chemotherapy_form_view, name="create"),
    path("", views.chemo_chart_index, name="index"),

    # ── Parameterized (hashid) URLs ──
    path("patient/<hashid:patient_id>/form/", chemotherapy_form_view, name="create"),
    path(
        "api/protocol/<hashid:protocol_id>/",
        views.protocol_detail_json,
        name="protocol_detail_json",
    ),
]
