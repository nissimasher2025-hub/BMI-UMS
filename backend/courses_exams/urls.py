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
from .views_grading import (
    GradeScaleViewSet,
    StudentGradeViewSet,
    GPACalculationViewSet,
    GradeChangeRequestViewSet,
    calculate_all_gpas,
    student_grade_summary,
)

router = DefaultRouter()
router.register(r'courses', CourseViewSet, basename='courses')
router.register(r'schedules', CourseScheduleViewSet, basename='course-schedules')
router.register(r'exams', ExamViewSet, basename='exams')
router.register(r'registrations', ExamRegistrationViewSet, basename='exam-registrations')
router.register(r'grade-scales', GradeScaleViewSet, basename='grade-scales')
router.register(r'grades', StudentGradeViewSet, basename='grades')
router.register(r'gpa', GPACalculationViewSet, basename='gpa')
router.register(r'grade-changes', GradeChangeRequestViewSet, basename='grade-changes')

urlpatterns = [
    path('', include(router.urls)),
    path('results/', ExamResultsView.as_view(), name='exam-results'),
    path('timetable/', StudentTimetableView.as_view(), name='student-timetable'),
    path('calculate-all-gpas/', calculate_all_gpas, name='calculate-all-gpas'),
    path('grade-summary/<str:student_id>/', student_grade_summary, name='grade-summary-id'),
    path('grade-summary/', student_grade_summary, name='grade-summary'),
]
