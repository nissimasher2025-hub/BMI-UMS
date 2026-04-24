from django.urls import path
from .views import (
    StudentDashboardView,
    CourseEnrollmentListView,
    CourseEnrollmentDetailView,
    AttendanceListView,
    StudentTranscriptView,
)

urlpatterns = [
    path('dashboard/', StudentDashboardView.as_view(), name='student_dashboard'),
    path('enrollments/', CourseEnrollmentListView.as_view(), name='enrollment_list'),
    path('enrollments/<int:pk>/', CourseEnrollmentDetailView.as_view(), name='enrollment_detail'),
    path('attendance/', AttendanceListView.as_view(), name='attendance_list'),
    path('transcript/', StudentTranscriptView.as_view(), name='student_transcript'),
]
