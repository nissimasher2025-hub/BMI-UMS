from django.db import models
from django.conf import settings


class Course(models.Model):
    """Academic courses offered by the university."""
    
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    department = models.CharField(max_length=100)
    program = models.CharField(max_length=100)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='intermediate')
    
    credits = models.PositiveIntegerField(default=3)
    contact_hours = models.PositiveIntegerField(default=45)
    
    prerequisites = models.ManyToManyField('self', blank=True, symmetrical=False)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='courses_teaching'
    )
    
    syllabus = models.FileField(upload_to='courses/syllabi/', blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Course'
        verbose_name_plural = 'Courses'
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def get_grading_weights(self):
        """Get default grading weights for this course."""
        # Default weights - can be overridden by course-specific settings
        return {
            'assignments': 0.30,
            'midterm': 0.20,
            'final': 0.40,
            'project': 0.10,
            'participation': 0.00,
        }


class Exam(models.Model):
    """Examinations/Assessments for courses."""
    
    EXAM_TYPES = [
        ('midterm', 'Midterm Examination'),
        ('final', 'Final Examination'),
        ('quiz', 'Quiz'),
        ('assignment', 'Assignment'),
        ('project', 'Project'),
        ('practical', 'Practical Exam'),
    ]
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='exams'
    )
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    max_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100)
    passing_marks = models.DecimalField(max_digits=5, decimal_places=2, default=40)
    weight_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100,
        help_text='Weight in overall course grade (%)'
    )
    
    date = models.DateField()
    start_time = models.TimeField()
    duration_minutes = models.PositiveIntegerField(default=120)
    
    location = models.CharField(max_length=100, blank=True)
    instructions = models.TextField(blank=True)
    
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Exam'
        verbose_name_plural = 'Exams'
        ordering = ['-date', 'start_time']
    
    def __str__(self):
        return f"{self.course.code} - {self.get_exam_type_display()}"


class ExamRegistration(models.Model):
    """Student registrations for exams."""
    
    STATUS_CHOICES = [
        ('registered', 'Registered'),
        ('attended', 'Attended'),
        ('absent', 'Absent'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name='registrations'
    )
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='exam_registrations'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='registered')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    registered_at = models.DateTimeField(auto_now_add=True)
    attended_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Exam Registration'
        verbose_name_plural = 'Exam Registrations'
        unique_together = ['exam', 'student']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.exam}"
    
    @property
    def percentage(self):
        if self.marks_obtained is not None and self.exam.max_marks > 0:
            return (self.marks_obtained / self.exam.max_marks) * 100
        return None
    
    @property
    def passed(self):
        if self.marks_obtained is not None:
            return self.marks_obtained >= self.exam.passing_marks
        return None


class CourseSchedule(models.Model):
    """Weekly schedule for courses."""
    
    DAYS_OF_WEEK = [
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
        ('sunday', 'Sunday'),
    ]
    
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='schedules'
    )
    day_of_week = models.CharField(max_length=10, choices=DAYS_OF_WEEK, default='monday')
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=50)
    
    semester = models.CharField(max_length=20)
    year = models.PositiveIntegerField()
    
    class Meta:
        verbose_name = 'Course Schedule'
        verbose_name_plural = 'Course Schedules'
        ordering = ['day_of_week', 'start_time']
    
    def __str__(self):
        return f"{self.course.code} - {self.get_day_of_week_display()} {self.start_time}"
