from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CourseViewSet,
    CourseScheduleViewSet,
    ExamViewSet,
    ExamRegistrationViewSet,
    ExamResultsView,
    StudentTimetableView,
)

router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='courses')
router.register(r'schedules', CourseScheduleViewSet, basename='course-schedules')
router.register(r'exams', ExamViewSet, basename='exams')
router.register(r'registrations', ExamRegistrationViewSet, basename='exam-registrations')

urlpatterns = [
    path('', include(router.urls)),
    path('results/', ExamResultsView.as_view(), name='exam-results'),
    path('timetable/', StudentTimetableView.as_view(), name='student-timetable'),
]
