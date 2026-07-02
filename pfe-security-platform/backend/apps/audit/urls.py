from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'vulnerabilities', views.VulnerabilityViewSet, basename='vulnerability')
router.register(r'suggestions', views.ExploitSuggestionViewSet, basename='exploit-suggestion')
router.register(r'', views.AuditViewSet, basename='audit')

urlpatterns = [
    path('', include(router.urls)),
]
