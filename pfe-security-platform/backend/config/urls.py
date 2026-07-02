from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/targets/', include('apps.targets.urls')),
    path('api/discovery/', include('apps.discovery.urls')),
    path('api/audits/', include('apps.audit.urls')),
    path('api/exploitation/', include('apps.exploitation.urls')),
    path('api/stealth/', include('apps.stealth.urls')),
    path('api/redteam/', include('apps.red_team.urls')),
    path('api/wazuh/', include('apps.wazuh_integration.urls')),
    path('api/reports/', include('apps.reporting.urls')),
    path('api/dashboard/', include('apps.dashboard.urls')),
    path('api/logs/', include('apps.action_log.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
