from django.urls import path
from . import views

app_name = 'radiation_therapy'

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path(
        'patient/form/',
        views.radiation_therapy_form,
        name='create',
    ),
    path(
        'patient/edit/',
        views.radiation_therapy_form,
        name='edit',
    ),
    path(
        'patient/view/',
        views.radiation_therapy_detail,
        name='view',
    ),
    path(
        'patient/delete/',
        views.radiation_therapy_delete,
        name='delete',
    ),
    path(
        'patient/',
        views.radiation_therapy_list,
        name='list',
    ),

    # ── Parameterized (hashid) URLs ──
    path(
        'patient/<hashid:patient_id>/form/',
        views.radiation_therapy_form,
        name='create',
    ),
    path(
        'patient/<hashid:patient_id>/edit/<hashid:rt_id>/',
        views.radiation_therapy_form,
        name='edit',
    ),
    path(
        'patient/<hashid:patient_id>/view/<hashid:rt_id>/',
        views.radiation_therapy_detail,
        name='view',
    ),
    path(
        'patient/<hashid:patient_id>/delete/<hashid:rt_id>/',
        views.radiation_therapy_delete,
        name='delete',
    ),
    path(
        'patient/<hashid:patient_id>/',
        views.radiation_therapy_list,
        name='list',
    ),
]