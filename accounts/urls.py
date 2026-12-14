from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    # ############################################################
    # # USER-AUTHENTICATION-FLOW
    # ############################################################
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('set-new-password/', views.set_new_password_view, name='set_new_password'),

    # ############################################################
    # # ADMIN-USER-MANAGEMENT-LISTING
    # ############################################################
    path('users/', views.user_management_list, name='user_list'),
    path('users/edit/<hashid:user_id>/', views.edit_user_access, name='edit_user'),
    path('users/delete/<hashid:user_id>/', views.delete_user, name='delete_user'),
    path('users/create-staff/', views.create_staff_view, name='create_staff'),

    # ############################################################
    # # ADMIN-APPROVAL-CONTROLS
    # ############################################################
    path('users/approve/<hashid:user_id>/', views.approve_user, name='approve_user'),
    path('users/revoke/<hashid:user_id>/', views.revoke_approval, name='revoke_approval'),
    path('users/approve-reset/<hashid:user_id>/', views.approve_password_reset, name='approve_password_reset'),

    # Add this one line to urlpatterns:
    path('api/departments-for-role/<hashid:role_id>/', views.departments_for_role, name='departments_for_role'),
    path('api/check-email/', views.check_email_availability, name='check_email'),
    path('api/notifications/', views.get_admin_notifications_api, name='get_notifications'),
    path('api/notifications/<hashid:notification_id>/mark-read/', views.mark_notification_read, name='mark_notification_read'),
    path('api/patient-notifications/', views.get_patient_notifications_api, name='get_patient_notifications'),
    path('api/patient-notifications/<hashid:notification_id>/mark-read/', views.mark_patient_notification_read, name='mark_patient_notification_read'),
]