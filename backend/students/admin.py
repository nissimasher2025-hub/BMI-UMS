from django.contrib import admin
from .models import CourseEnrollment, Attendance


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'semester', 'year', 'grade', 'enrolled_at']
    list_filter = ['semester', 'year', 'grade']
    search_fields = ['student__student_id', 'student__user__username', 'course__code', 'course__name']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'date', 'status', 'recorded_by']
    list_filter = ['status', 'date']
    search_fields = ['student__student_id', 'course__code']
