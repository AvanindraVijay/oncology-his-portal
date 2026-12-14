from django.urls import path

from . import views

app_name = "rbac"

urlpatterns = [
    path("", views.rbac_home, name="home"),
    path("access-control/", views.access_control, name="access_control"),
    path("access-control/delete/", views.access_control_delete, name="access_control_delete"),
    path("dropdown-masters/", views.dropdown_master, name="dropdown_master"),
    path("dropdown-masters/delete/<str:master_type>/<int:pk>/", views.dropdown_master_delete, name="dropdown_master_delete"),
    path("<str:master_type>/", views.master_list, name="master_list"),
    path("<str:master_type>/<int:pk>/edit/", views.master_update, name="master_update"),
    path("<str:master_type>/<int:pk>/delete/", views.master_delete, name="master_delete"),
]
