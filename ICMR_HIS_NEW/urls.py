"""
URL configuration for ICMR_HIS_NEW project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, register_converter
from django.conf import settings
from django.views.generic import RedirectView
from django.conf.urls.static import static
from accounts import views
from .converters import HashidIdConverter
from .views import transcribe_audio_api

register_converter(HashidIdConverter, 'hashid')


urlpatterns = [
    path('', RedirectView.as_view(pattern_name='dashboard:landing', permanent=False)),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('dashboard/' , include(('dashboard.urls' , 'dashboard'), namespace = 'dashboard')),
    path('captcha/', include('captcha.urls')),
    path('cancer-registry/', include(('core_from.urls', 'core_from'), namespace='core_from')),
    path('chemo-chart/', include(('chemo_chart.urls', 'chemo_chart'), namespace='chemo_chart')),
    path('users/', views.user_management_list, name='user_list'),
    path('day-care/', include('day_care.urls')),
    path('patient-registry/', include('registration.urls')),
    path('radiation-therapy/', include('radiation_therapy.urls')),
    path('followup/', include('FollowUp.urls')),
    path('surgery/', include('surgery.urls')),
    path('rbac/', include(('rbac.urls', 'rbac'), namespace='rbac')),
    path('api/transcribe/', transcribe_audio_api, name='api_transcribe'),
]

handler400 = 'error_handler.views.error_400'
handler403 = 'error_handler.views.error_403'
handler404 = 'error_handler.views.error_404'
handler500 = 'error_handler.views.error_500'


# ============================================
# MEDIA FILES (For File Uploads)
# ============================================
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
