from django.urls import path
from . import views

app_name = 'core_from'

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path('user-home/', views.user_home_view, name='user_home'),
    path('form/', views.core_form_view, name='core_form'),
    path('patient/view/', views.patient_detail_view, {'mode': 'view'}, name='patient_detail'),
    path('patient/edit/', views.patient_detail_view, {'mode': 'edit'}, name='patient_detail_edit'),
    path('patient/delete/', views.patient_delete, name='patient_delete'),
    path('patient/treatment-details/', views.treatment_details, name='treatment_details'),
    path('submit-core/', views.submit_core, name='submit_core'),
    path('reset-form/', views.reset_form, name='reset_form'),
    path('api/icdo-options/', views.icdo_options_api, name='icdo_options_api'),

    # ── Parameterized (hashid) URLs ──
    path('patient/<hashid:patient_id>/view/', views.patient_detail_view, {'mode': 'view'}, name='patient_detail'),
    path('patient/<hashid:patient_id>/edit/', views.patient_detail_view, {'mode': 'edit'}, name='patient_detail_edit'),
    path('patient/<hashid:patient_id>/delete/', views.patient_delete, name='patient_delete'),
    path('patient/<hashid:patient_id>/treatment-details/', views.treatment_details, name='treatment_details'),
]