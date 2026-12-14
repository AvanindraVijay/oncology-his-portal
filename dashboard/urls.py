from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

app_name = 'dashboard'

urlpatterns = [
    # ============================================
    # LANDING PAGE (Public)
    # ============================================
    path('', views.landing_page, name='landing'),

    # ############################################################
    # # MAIN-DASHBOARD-LANDING-PAGES
    # ############################################################
    path('user-home/', views.user_home_view, name='user_home'),
    path('admin-dashboard/', views.admin_home_view, name='admin_home'),
    path("receptionist-dashboard/", views.receptionist_dashboard_view, name="receptionist_dashboard"),
    path('resident-dashboard/', views.resident_home, name='resident_home'),
    
    # ── Clean (Parameterless) URLs ──
    path('patient-dashboard/', views.patient_dashboard_view, name='patient_dashboard'),
    path('patient-dashboard/patient-registry-wrapper/', views.patient_dashboard_view, {'section': 'patient-registry-wrapper'}, name='patient_dashboard_registry_section'),
    path('profile/', views.profile, name='profile'),
    path('settings/', views.settings_view, name='settings'),

    # ── Parameterized (hashid) URLs ──
    path('patient-dashboard/<hashid:patient_id>/', views.patient_dashboard_view, name='patient_dashboard'),
    path('patient-dashboard/<hashid:patient_id>/patient-registry-wrapper/', views.patient_dashboard_view, {'section': 'patient-registry-wrapper'}, name='patient_dashboard_registry_section'),
    path('profile/<hashid:user_id>/', views.profile, name='profile'),

    # ── Other views ──
    path('all-patients/', views.all_patients_view, name='all_patients'),
    path('all-appointed-patients/', views.all_appointed_patients, name='all_appointed_patients'),
    path('ui-kit/', views.ui_kit_view, name='ui_kit'),
    path('doctor-dashboard/', views.doctor_dashboard_view, name='doctor_dashboard'),
    path('api/schedules/', views.get_schedules_api, name='get_schedules_api'),
    path('api/calendar/', views.get_calendar_api, name='get_calendar_api'),
    path('schedule/create/', views.create_schedule, name='create_schedule'),
    path('schedule/edit/', views.edit_schedule, name='edit_schedule'),
    path('schedule/delete/<hashid:schedule_id>/', views.delete_schedule, name='delete_schedule'),
    path('api/patients/search/', views.global_patient_search_api, name='global_patient_search_api'),
    
    # ── Chat API URLs ──
    path('api/chat/unread/', views.get_unread_messages, name='get_unread_messages'),
    path('api/chat/search/', views.search_users_for_chat, name='search_users_for_chat'),
    path('api/chat/history/<int:user_id>/', views.get_chat_history, name='get_chat_history'),
    path('api/chat/send/', views.send_message, name='send_message'),

    # Request Log URLs
    path('request-log/', views.request_log_view, name='request_log'),
    path('request-log/approve/<int:request_id>/', views.approve_profile_request, name='approve_profile_request'),
    path('request-log/reject/<int:request_id>/', views.reject_profile_request, name='reject_profile_request'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)