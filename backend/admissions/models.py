from django.db import models
from django.conf import settings


class AdmissionApplication(models.Model):
    """Admission application from prospective students."""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('waitlisted', 'Waitlisted'),
    ]
    
    PROGRAM_CHOICES = [
        ('bsc_cs', 'B.Sc. Computer Science'),
        ('bse_eng', 'B.Sc. Software Engineering'),
        ('bsc_it', 'B.Sc. Information Technology'),
        ('bsc_ds', 'B.Sc. Data Science'),
        ('bsc_ai', 'B.Sc. Artificial Intelligence'),
        ('bcom', 'B.Com. Business Administration'),
        ('bba', 'BBA - Bachelor of Business Administration'),
        ('bsc_bio', 'B.Sc. Biotechnology'),
        ('bsc_math', 'B.Sc. Mathematics'),
        ('ba_english', 'B.A. English Literature'),
    ]
    
    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='admission_applications'
    )
    
    # Personal Information
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    date_of_birth = models.DateField()
    address = models.TextField()
    
    # Program Information
    program = models.CharField(max_length=50, choices=PROGRAM_CHOICES)
    intake_semester = models.CharField(max_length=20)
    intake_year = models.PositiveIntegerField()
    
    # Academic Background
    previous_school = models.CharField(max_length=200)
    previous_gpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    previous_certificates = models.FileField(
        upload_to='admissions/certificates/',
        blank=True,
        help_text='Previous academic certificates and transcripts'
    )
    
    # Application Status
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='draft'
    )
    
    # Admission Number (auto-generated)
    admission_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text='Auto-generated admission number (e.g., ZAM-BA226-001)'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications'
    )
    
    # Interview & Decision
    interview_date = models.DateTimeField(null=True, blank=True)
    interview_notes = models.TextField(blank=True)
    decision_notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Admission Application'
        verbose_name_plural = 'Admission Applications'
        ordering = ['-created_at']
        unique_together = ['applicant', 'program', 'intake_semester', 'intake_year']
    
    def __str__(self):
        return f"{self.full_name} - {self.get_program_display()} ({self.status})"
    
    def submit(self):
        """Submit the application for review."""
        from django.utils import timezone
        self.status = 'submitted'
        self.submitted_at = timezone.now()
        self.save()
    
    def accept(self, reviewed_by_user, notes=''):
        """Accept the application."""
        from django.utils import timezone
        self.status = 'accepted'
        self.reviewed_at = timezone.now()
        self.reviewed_by = reviewed_by_user
        self.decision_notes = notes
        self.save()
    
    def reject(self, reviewed_by_user, notes=''):
        """Reject the application."""
        from django.utils import timezone
        self.status = 'rejected'
        self.reviewed_at = timezone.now()
        self.reviewed_by = reviewed_by_user
        self.decision_notes = notes
        self.save()


class AdmissionDocument(models.Model):
    """Additional documents for admission applications."""
    
    DOCUMENT_TYPES = [
        ('transcript', 'Academic Transcript'),
        ('certificate', 'Certificate'),
        ('id_proof', 'ID Proof'),
        ('photo', 'Passport Photo'),
        ('recommendation', 'Recommendation Letter'),
        ('essay', 'Personal Statement/Essay'),
        ('other', 'Other Document'),
    ]
    
    application = models.ForeignKey(
        AdmissionApplication,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='admissions/documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Admission Document'
        verbose_name_plural = 'Admission Documents'
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.application.full_name}"


class ProgramIntake(models.Model):
    """Program intake schedule and capacity."""
    
    program_code = models.CharField(max_length=50, choices=AdmissionApplication.PROGRAM_CHOICES)
    program_name = models.CharField(max_length=200, blank=True)
    intake_semester = models.CharField(max_length=20)
    intake_year = models.PositiveIntegerField()
    max_capacity = models.PositiveIntegerField(default=100)
    current_applications = models.PositiveIntegerField(default=0)
    application_start = models.DateField()
    application_deadline = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Program Intake'
        verbose_name_plural = 'Program Intakes'
        unique_together = ['program_code', 'intake_semester', 'intake_year']
        ordering = ['-intake_year', 'intake_semester']
    
    def __str__(self):
        return f"{self.program_code} - {self.intake_semester} {self.intake_year}"
    
    @property
    def applications_count(self):
        return AdmissionApplication.objects.filter(
            program=self.program_code,
            intake_semester=self.intake_semester,
            intake_year=self.intake_year
        ).count()
    
    @property
    def available_slots(self):
        return self.max_capacity - self.applications_count
