from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'mitre', views.MitreMappingViewSet, basename='mitre')
router.register(r'chains', views.AttackChainViewSet, basename='chain')

urlpatterns = [
    path('', include(router.urls)),
]
