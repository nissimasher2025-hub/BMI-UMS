from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AdmissionApplicationViewSet, ProgramIntakeViewSet

router = DefaultRouter()
router.register(r'applications', AdmissionApplicationViewSet, basename='applications')
router.register(r'intakes', ProgramIntakeViewSet, basename='intakes')

urlpatterns = [
    path('', include(router.urls)),
]
