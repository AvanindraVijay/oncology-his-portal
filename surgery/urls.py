from django.urls import path
from . import views

app_name = 'surgery'

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path(
        'patient/form/',
        views.surgery_form,
        name='create',
    ),
    path(
        'patient/edit/',
        views.surgery_form,
        name='edit',
    ),
    path(
        'patient/delete/',
        views.surgery_delete,
        name='delete',
    ),
    path(
        'patient/',
        views.surgery_list,
        name='list',
    ),

    # ── Parameterized (hashid) URLs ──
    path(
        'patient/<hashid:patient_id>/form/',
        views.surgery_form,
        name='create',
    ),
    path(
        'patient/<hashid:patient_id>/edit/<hashid:surgery_id>/',
        views.surgery_form,
        name='edit',
    ),
    path(
        'patient/<hashid:patient_id>/delete/<hashid:surgery_id>/',
        views.surgery_delete,
        name='delete',
    ),
    path(
        'patient/<hashid:patient_id>/',
        views.surgery_list,
        name='list',
    ),
]
