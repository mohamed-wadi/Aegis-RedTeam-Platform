from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'config', views.WazuhConfigViewSet, basename='wazuh-config')
router.register(r'alerts', views.WazuhAlertViewSet, basename='wazuh-alert')

urlpatterns = [
    path('', include(router.urls)),
]
