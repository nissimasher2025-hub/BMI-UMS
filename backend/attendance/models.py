from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class CourseSession(models.Model):
    """A specific class session for attendance tracking."""
    
    course = models.ForeignKey(
        'courses_exams.Course',
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conducted_sessions'
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    
    # Location
    venue = models.CharField(max_length=100, blank=True)
    is_online = models.BooleanField(default=False)
    meeting_link = models.URLField(blank=True)
    
    # Session settings
    ATTENDANCE_METHODS = [
        ('manual', 'Manual Roll Call'),
        ('qr_code', 'QR Code Scan'),
        ('biometric', 'Biometric'),
        ('self', 'Self Check-in'),
    ]
    attendance_method = models.CharField(
        max_length=20,
        choices=ATTENDANCE_METHODS,
        default='manual'
    )
    
    # QR Code for attendance (auto-generated)
    qr_code_token = models.CharField(max_length=64, blank=True, unique=True)
    qr_code_expires = models.DateTimeField(null=True, blank=True)
    
    # Status
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('ongoing', 'Ongoing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-start_time']
        indexes = [
            models.Index(fields=['course', 'date']),
            models.Index(fields=['instructor', 'date']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"{self.course.code} - {self.title} ({self.date})"
    
    @property
    def duration_minutes(self):
        """Calculate session duration in minutes."""
        from datetime import datetime
        start = datetime.combine(self.date, self.start_time)
        end = datetime.combine(self.date, self.end_time)
        return int((end - start).total_seconds() / 60)


class AttendanceRecord(models.Model):
    """Individual student attendance record."""
    
    session = models.ForeignKey(
        CourseSession,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    
    # Attendance status
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
        ('medical', 'Medical Leave'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='absent'
    )
    
    # Check-in details
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)
    
    # For late arrivals
    minutes_late = models.PositiveIntegerField(default=0)
    
    # Verification method
    VERIFICATION_METHODS = [
        ('manual', 'Manual'),
        ('qr_scan', 'QR Code Scan'),
        ('biometric', 'Biometric'),
        ('system', 'System'),
    ]
    verified_by = models.CharField(
        max_length=20,
        choices=VERIFICATION_METHODS,
        default='manual'
    )
    verified_by_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_attendance'
    )
    
    # Device/Location info
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    device_info = models.CharField(max_length=200, blank=True)
    
    # Notes
    remarks = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['session', 'student']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['student', 'session']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.student.student_id} - {self.session.title} ({self.status})"


class AttendancePolicy(models.Model):
    """Attendance policy configuration per course."""
    
    course = models.OneToOneField(
        'courses_exams.Course',
        on_delete=models.CASCADE,
        related_name='attendance_policy'
    )
    
    # Policy settings
    minimum_attendance_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=75.00,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Minimum attendance % required to pass"
    )
    
    late_threshold_minutes = models.PositiveIntegerField(
        default=15,
        help_text="Minutes after start considered 'late'"
    )
    
    # Calculation rules
    count_late_as_present = models.BooleanField(
        default=True,
        help_text="Count late arrivals as present for percentage"
    )
    
    excused_absences_allowed = models.PositiveIntegerField(
        default=3,
        help_text="Number of excused absences allowed"
    )
    
    # Auto-actions
    auto_mark_absent = models.BooleanField(
        default=True,
        help_text="Auto-mark absent if not checked in"
    )
    
    # Notifications
    notify_on_low_attendance = models.BooleanField(default=True)
    low_attendance_threshold = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=80.00
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'Attendance Policies'
    
    def __str__(self):
        return f"Policy for {self.course.code}"


class AttendanceReport(models.Model):
    """Generated attendance reports."""
    
    REPORT_TYPES = [
        ('daily', 'Daily Report'),
        ('weekly', 'Weekly Report'),
        ('monthly', 'Monthly Report'),
        ('course', 'Course Report'),
        ('student', 'Student Report'),
    ]
    
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    
    # Filters used
    course = models.ForeignKey(
        'courses_exams.Course',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    
    date_from = models.DateField()
    date_to = models.DateField()
    
    # Report data (JSON)
    report_data = models.JSONField()
    
    # Summary stats
    total_sessions = models.PositiveIntegerField(default=0)
    total_students = models.PositiveIntegerField(default=0)
    average_attendance = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )
    
    # File export
    pdf_file = models.FileField(
        upload_to='attendance/reports/',
        blank=True
    )
    excel_file = models.FileField(
        upload_to='attendance/reports/',
        blank=True
    )
    
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='generated_attendance_reports'
    )
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.title} ({self.generated_at.date()})"
