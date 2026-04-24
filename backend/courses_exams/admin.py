from django.contrib import admin
from .models import Course, Exam, ExamRegistration, CourseSchedule


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'department', 'credits', 'instructor', 'is_active']
    list_filter = ['department', 'level', 'is_active']
    search_fields = ['code', 'name', 'description']
    filter_horizontal = ['prerequisites']


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['course', 'exam_type', 'date', 'start_time', 'max_marks', 'is_published']
    list_filter = ['exam_type', 'date', 'is_published']
    search_fields = ['title', 'course__code']


@admin.register(ExamRegistration)
class ExamRegistrationAdmin(admin.ModelAdmin):
    list_display = ['exam', 'student', 'status', 'marks_obtained', 'registered_at']
    list_filter = ['status']
    search_fields = ['student__student_id', 'exam__course__code']


@admin.register(CourseSchedule)
class CourseScheduleAdmin(admin.ModelAdmin):
    list_display = ['course', 'day_of_week', 'start_time', 'end_time', 'room']
    list_filter = ['day_of_week', 'semester', 'year']
    search_fields = ['course__code', 'room']
