from django.urls import path
from . import views

app_name = 'day_care'

urlpatterns = [
    # ── Clean (Parameterless) URLs ──
    path('form/', views.global_daycare, name='drug_administration'),
    path('patient/', views.patient_daycare, name='patient_daycare'),
    path('delete/', views.delete_daycare_entry, name='delete_entry'),
    path('api/patient-search/', views.patient_autocomplete, name='patient_search'),
    path('api/daycare-entries/', views.api_daycare_entries, name='api_daycare_entries'),

    # ── Parameterized (hashid) URLs ──
    path('patient/<hashid:patient_id>/', views.patient_daycare, name='patient_daycare'),
    path('api/patient-chemo/<hashid:patient_id>/', views.api_patient_chemo, name='api_patient_chemo'),
    path('api/daycare-entry/<hashid:entry_id>/', views.api_daycare_entry, name='api_daycare_entry'),
    path('delete/<hashid:entry_id>/', views.delete_daycare_entry, name='delete_entry'),
]