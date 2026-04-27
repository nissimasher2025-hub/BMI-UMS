from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'sessions', views.CourseSessionViewSet, basename='session')
router.register(r'records', views.AttendanceRecordViewSet, basename='record')
router.register(r'policies', views.AttendancePolicyViewSet, basename='policy')
router.register(r'reports', views.AttendanceReportViewSet, basename='report')

urlpatterns = [
    path('', include(router.urls)),
    path('summary/<str:student_id>/', views.student_attendance_summary, name='student-summary'),
    path('summary/', views.student_attendance_summary, name='my-summary'),
]
