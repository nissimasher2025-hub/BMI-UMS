from django.db import models
from django.conf import settings


class CourseEnrollment(models.Model):
    """Student enrollment in courses."""
    
    GRADE_CHOICES = [
        ('A+', 'A+'), ('A', 'A'), ('A-', 'A-'),
        ('B+', 'B+'), ('B', 'B'), ('B-', 'B-'),
        ('C+', 'C+'), ('C', 'C'), ('C-', 'C-'),
        ('D+', 'D+'), ('D', 'D'), ('F', 'F'),
        ('I', 'Incomplete'), ('W', 'Withdrawn'),
    ]
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    course = models.ForeignKey(
        'courses_exams.Course',
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    semester = models.CharField(max_length=20)
    year = models.PositiveIntegerField()
    enrolled_at = models.DateTimeField(auto_now_add=True)
    grade = models.CharField(max_length=2, choices=GRADE_CHOICES, blank=True, null=True)
    grade_points = models.DecimalField(max_digits=3, decimal_places=2, blank=True, null=True)
    
    class Meta:
        verbose_name = 'Course Enrollment'
        verbose_name_plural = 'Course Enrollments'
        unique_together = ['student', 'course', 'semester', 'year']
        ordering = ['-year', '-semester']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.course.code} ({self.semester} {self.year})"
    
    def calculate_grade_points(self):
        """Calculate grade points based on grade."""
        grade_map = {
            'A+': 4.0, 'A': 4.0, 'A-': 3.7,
            'B+': 3.3, 'B': 3.0, 'B-': 2.7,
            'C+': 2.3, 'C': 2.0, 'C-': 1.7,
            'D+': 1.3, 'D': 1.0, 'F': 0.0,
        }
        if self.grade and self.grade in grade_map:
            self.grade_points = grade_map[self.grade]
        return self.grade_points


class Attendance(models.Model):
    """Student attendance records."""
    
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
        ('excused', 'Excused'),
    ]
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='attendances'
    )
    course = models.ForeignKey(
        'courses_exams.Course',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True
    )
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        unique_together = ['student', 'course', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.date} - {self.get_status_display()}"
