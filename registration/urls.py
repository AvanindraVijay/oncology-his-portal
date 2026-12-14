# registration/urls.py

from django.urls import path
from . import views

app_name = "patient-registry"

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path("form/", views.registration_view, name="registration"),
    path("patient/view/", views.edit_registration, {"mode": "view"}, name="edit_registration"),
    path("patient/edit/", views.edit_registration, {"mode": "edit"}, name="edit_registration_edit"),

    # ── Parameterized (hashid) URLs ──
    path("patient/<hashid:patient_id>/view/", views.edit_registration, {"mode": "view"}, name="edit_registration"),
    path("patient/<hashid:patient_id>/edit/", views.edit_registration, {"mode": "edit"}, name="edit_registration_edit"),

    # ── Section AJAX saves (JSON) ─────────────────────────────────────────────
    path("save-section1/", views.save_section1, name="save_section1"),
    path("save-section2/", views.save_section2, name="save_section2"),
    path("save-section3/", views.save_section3, name="save_section3"),
    path("save-section4/", views.save_section4, name="save_section4"),
    path("save-section5/", views.save_section5, name="save_section5"),

    # ── Clinical document upload (multipart, separate from section 2 JSON) ────
    path("save-clinical-documents/", views.save_clinical_documents, name="save_clinical_documents"),

    # ── Clinical document soft-delete ─────────────────────────────────────────
    path("remove-clinical-document/<hashid:doc_id>/", views.remove_clinical_document, name="remove_clinical_document"),
]