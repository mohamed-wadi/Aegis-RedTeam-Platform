from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'proxies', views.ProxyConfigViewSet, basename='proxy')
router.register(r'tor', views.TorConfigViewSet, basename='tor')

urlpatterns = [
    path('', include(router.urls)),
]
