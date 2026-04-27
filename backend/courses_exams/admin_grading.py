from django.contrib import admin
from .grading_models import GradeScale, StudentGrade, GPACalculation, GradeChangeRequest


@admin.register(GradeScale)
class GradeScaleAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_default', 'is_active', 'created_at']
    list_filter = ['is_default', 'is_active']


@admin.register(StudentGrade)
class StudentGradeAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'course', 'academic_year', 'semester',
        'total_percentage', 'letter_grade', 'is_published'
    ]
    list_filter = ['academic_year', 'semester', 'letter_grade', 'is_published']
    search_fields = [
        'student__student_id', 'student__user__first_name',
        'student__user__last_name', 'course__code'
    ]


@admin.register(GPACalculation)
class GPACalculationAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'academic_year', 'semester',
        'semester_gpa', 'cumulative_gpa', 'academic_standing'
    ]
    list_filter = ['academic_year', 'semester', 'academic_standing']


@admin.register(GradeChangeRequest)
class GradeChangeRequestAdmin(admin.ModelAdmin):
    list_display = [
        'grade', 'original_grade', 'requested_grade',
        'status', 'requested_by', 'created_at'
    ]
    list_filter = ['status', 'created_at']
