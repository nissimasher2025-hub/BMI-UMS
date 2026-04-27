from django.contrib import admin
from .models import CourseSession, AttendanceRecord, AttendancePolicy, AttendanceReport


@admin.register(CourseSession)
class CourseSessionAdmin(admin.ModelAdmin):
    list_display = [
        'course', 'title', 'date', 'start_time', 
        'status', 'attendance_method', 'instructor'
    ]
    list_filter = ['status', 'attendance_method', 'date', 'course']
    search_fields = ['title', 'course__code', 'course__name']
    date_hierarchy = 'date'
    filter_horizontal = []


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'session', 'status', 'check_in_time', 
        'minutes_late', 'verified_by'
    ]
    list_filter = ['status', 'verified_by', 'created_at']
    search_fields = [
        'student__student_id', 'student__user__first_name', 
        'student__user__last_name', 'session__title'
    ]
    date_hierarchy = 'created_at'


@admin.register(AttendancePolicy)
class AttendancePolicyAdmin(admin.ModelAdmin):
    list_display = [
        'course', 'minimum_attendance_percentage', 
        'late_threshold_minutes', 'auto_mark_absent'
    ]
    list_filter = ['auto_mark_absent', 'notify_on_low_attendance']


@admin.register(AttendanceReport)
class AttendanceReportAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'report_type', 'generated_by', 'generated_at'
    ]
    list_filter = ['report_type', 'generated_at']
    date_hierarchy = 'generated_at'
