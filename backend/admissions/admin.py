from django.contrib import admin
from .models import AdmissionApplication, AdmissionDocument, ProgramIntake


class AdmissionDocumentInline(admin.TabularInline):
    model = AdmissionDocument
    extra = 0


@admin.register(AdmissionApplication)
class AdmissionApplicationAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'program', 'intake_semester', 'intake_year', 'status', 'created_at']
    list_filter = ['status', 'program', 'intake_semester', 'intake_year']
    search_fields = ['full_name', 'email', 'phone', 'previous_school']
    readonly_fields = ['created_at', 'updated_at', 'submitted_at', 'reviewed_at']
    inlines = [AdmissionDocumentInline]
    fieldsets = (
        ('Personal Information', {
            'fields': ('applicant', 'full_name', 'email', 'phone', 'date_of_birth', 'address')
        }),
        ('Program Information', {
            'fields': ('program', 'intake_semester', 'intake_year')
        }),
        ('Academic Background', {
            'fields': ('previous_school', 'previous_gpa', 'previous_certificates')
        }),
        ('Status & Review', {
            'fields': ('status', 'submitted_at', 'reviewed_at', 'reviewed_by', 'interview_date', 'interview_notes', 'decision_notes')
        }),
    )


@admin.register(ProgramIntake)
class ProgramIntakeAdmin(admin.ModelAdmin):
    list_display = ['program_code', 'intake_semester', 'intake_year', 'max_capacity', 'applications_count', 'available_slots', 'is_active']
    list_filter = ['program_code', 'intake_semester', 'intake_year', 'is_active']
    readonly_fields = ['applications_count', 'available_slots']
