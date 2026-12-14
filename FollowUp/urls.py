from django.urls import path
from . import views

app_name = "FollowUp"

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path("form/", views.followup_form_view, name="followup_form"),
    path("patient/view/", views.view_followup_form, name="view_followup"),
    path("patient/edit/", views.edit_followup_form, name="edit_followup"),
    path("", views.index, name="index"),

    # ── Parameterized (hashid) URLs ──
    path("patient/<hashid:user_id>/form", views.followup_form_view, name="followup_form"),
    path("patient/<hashid:core_id>/view/<hashid:followup_id>/", views.view_followup_form, name="view_followup"),
    path("patient/<hashid:core_id>/edit/<hashid:followup_id>/", views.edit_followup_form, name="edit_followup"),
]
