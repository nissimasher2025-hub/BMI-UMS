"""
Grading System Models - Grade calculation, GPA management, and academic standing.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings


class GradeScale(models.Model):
    """Configurable grade scale for the institution."""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Grade ranges
    grade_a_plus_min = models.DecimalField(max_digits=4, decimal_places=2, default=97.00)
    grade_a_min = models.DecimalField(max_digits=4, decimal_places=2, default=93.00)
    grade_a_minus_min = models.DecimalField(max_digits=4, decimal_places=2, default=90.00)
    grade_b_plus_min = models.DecimalField(max_digits=4, decimal_places=2, default=87.00)
    grade_b_min = models.DecimalField(max_digits=4, decimal_places=2, default=83.00)
    grade_b_minus_min = models.DecimalField(max_digits=4, decimal_places=2, default=80.00)
    grade_c_plus_min = models.DecimalField(max_digits=4, decimal_places=2, default=77.00)
    grade_c_min = models.DecimalField(max_digits=4, decimal_places=2, default=73.00)
    grade_c_minus_min = models.DecimalField(max_digits=4, decimal_places=2, default=70.00)
    grade_d_plus_min = models.DecimalField(max_digits=4, decimal_places=2, default=67.00)
    grade_d_min = models.DecimalField(max_digits=4, decimal_places=2, default=65.00)
    grade_f_max = models.DecimalField(max_digits=4, decimal_places=2, default=64.99)
    
    # GPA values
    grade_a_plus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=4.00)
    grade_a_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=4.00)
    grade_a_minus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=3.70)
    grade_b_plus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=3.30)
    grade_b_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=3.00)
    grade_b_minus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=2.70)
    grade_c_plus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=2.30)
    grade_c_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=2.00)
    grade_c_minus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=1.70)
    grade_d_plus_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=1.30)
    grade_d_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=1.00)
    grade_f_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Grade Scale'
        verbose_name_plural = 'Grade Scales'
    
    def __str__(self):
        return f"{self.name} {'(Default)' if self.is_default else ''}"
    
    def save(self, *args, **kwargs):
        if self.is_default:
            # Ensure only one default scale
            GradeScale.objects.filter(is_default=True).update(is_default=False)
        super().save(*args, **kwargs)
    
    def get_grade_from_percentage(self, percentage):
        """Get grade letter and GPA from percentage."""
        p = float(percentage)
        
        if p >= float(self.grade_a_plus_min):
            return 'A+', self.grade_a_plus_gpa
        elif p >= float(self.grade_a_min):
            return 'A', self.grade_a_gpa
        elif p >= float(self.grade_a_minus_min):
            return 'A-', self.grade_a_minus_gpa
        elif p >= float(self.grade_b_plus_min):
            return 'B+', self.grade_b_plus_gpa
        elif p >= float(self.grade_b_min):
            return 'B', self.grade_b_gpa
        elif p >= float(self.grade_b_minus_min):
            return 'B-', self.grade_b_minus_gpa
        elif p >= float(self.grade_c_plus_min):
            return 'C+', self.grade_c_plus_gpa
        elif p >= float(self.grade_c_min):
            return 'C', self.grade_c_gpa
        elif p >= float(self.grade_c_minus_min):
            return 'C-', self.grade_c_minus_gpa
        elif p >= float(self.grade_d_plus_min):
            return 'D+', self.grade_d_plus_gpa
        elif p >= float(self.grade_d_min):
            return 'D', self.grade_d_gpa
        else:
            return 'F', self.grade_f_gpa


class StudentGrade(models.Model):
    """Individual student grade for a course."""
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='grades'
    )
    course = models.ForeignKey(
        'Course',
        on_delete=models.CASCADE,
        related_name='student_grades'
    )
    
    # Semester info
    academic_year = models.CharField(max_length=10)
    semester = models.CharField(max_length=20)
    
    # Raw scores
    assignment_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    midterm_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    final_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    project_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    participation_score = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    extra_credit = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    
    # Calculated fields
    total_percentage = models.DecimalField(
        max_digits=6, decimal_places=2, default=0
    )
    letter_grade = models.CharField(max_length=3, blank=True)
    grade_points = models.DecimalField(
        max_digits=3, decimal_places=2, default=0
    )
    
    # Grade scale used
    grade_scale = models.ForeignKey(
        GradeScale,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    
    # Status
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    
    # Remarks
    remarks = models.TextField(blank=True)
    instructor_notes = models.TextField(blank=True)
    
    # Graded by
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='graded_records'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['student', 'course', 'academic_year', 'semester']
        ordering = ['-academic_year', '-semester', 'course__code']
        indexes = [
            models.Index(fields=['student', 'academic_year', 'semester']),
            models.Index(fields=['course', 'academic_year', 'semester']),
        ]
    
    def __str__(self):
        return f"{self.student.student_id} - {self.course.code} ({self.letter_grade})"
    
    def calculate_grade(self):
        """Calculate final grade based on component scores."""
        # Get course grading weights
        weights = self.course.get_grading_weights()
        
        # Calculate weighted total
        total = (
            float(self.assignment_score) * float(weights.get('assignments', 0.3)) +
            float(self.midterm_score) * float(weights.get('midterm', 0.2)) +
            float(self.final_score) * float(weights.get('final', 0.4)) +
            float(self.project_score) * float(weights.get('project', 0.1)) +
            float(self.participation_score) * float(weights.get('participation', 0.0)) +
            float(self.extra_credit)
        )
        
        # Cap at 100%
        self.total_percentage = min(total, 100)
        
        # Get grade scale
        if not self.grade_scale:
            self.grade_scale = GradeScale.objects.filter(is_default=True).first()
        
        # Calculate letter grade and GPA
        if self.grade_scale:
            self.letter_grade, self.grade_points = self.grade_scale.get_grade_from_percentage(
                self.total_percentage
            )
        else:
            # Default scale if none configured
            if self.total_percentage >= 90:
                self.letter_grade, self.grade_points = 'A', 4.0
            elif self.total_percentage >= 80:
                self.letter_grade, self.grade_points = 'B', 3.0
            elif self.total_percentage >= 70:
                self.letter_grade, self.grade_points = 'C', 2.0
            elif self.total_percentage >= 65:
                self.letter_grade, self.grade_points = 'D', 1.0
            else:
                self.letter_grade, self.grade_points = 'F', 0.0
        
        return self.total_percentage, self.letter_grade, self.grade_points


class GPACalculation(models.Model):
    """GPA calculation for a student in a specific period."""
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='gpa_records'
    )
    
    academic_year = models.CharField(max_length=10)
    semester = models.CharField(max_length=20)
    
    # GPA Types
    semester_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    cumulative_gpa = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    
    # Credits
    semester_credits_attempted = models.PositiveIntegerField(default=0)
    semester_credits_earned = models.PositiveIntegerField(default=0)
    cumulative_credits_attempted = models.PositiveIntegerField(default=0)
    cumulative_credits_earned = models.PositiveIntegerField(default=0)
    
    # Course count
    total_courses = models.PositiveIntegerField(default=0)
    courses_passed = models.PositiveIntegerField(default=0)
    courses_failed = models.PositiveIntegerField(default=0)
    
    # Academic Standing
    STANDING_CHOICES = [
        ('excellent', 'Excellent Standing'),
        ('good', 'Good Standing'),
        ('probation', 'Academic Probation'),
        ('suspension', 'Academic Suspension'),
        ('deans_list', "Dean's List"),
    ]
    academic_standing = models.CharField(
        max_length=20,
        choices=STANDING_CHOICES,
        default='good'
    )
    
    calculated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['student', 'academic_year', 'semester']
        ordering = ['-academic_year', '-semester']
    
    def __str__(self):
        return f"{self.student.student_id} - {self.academic_year} {self.semester} GPA: {self.semester_gpa}"
    
    def calculate_semester_gpa(self):
        """Calculate semester GPA from all grades."""
        grades = StudentGrade.objects.filter(
            student=self.student,
            academic_year=self.academic_year,
            semester=self.semester
        )
        
        total_points = 0
        total_credits = 0
        self.total_courses = grades.count()
        self.courses_passed = 0
        self.courses_failed = 0
        
        for grade in grades:
            credits = grade.course.credits
            total_points += float(grade.grade_points) * credits
            total_credits += credits
            
            if grade.letter_grade not in ['F']:
                self.courses_passed += 1
                self.semester_credits_earned += credits
            else:
                self.courses_failed += 1
        
        self.semester_credits_attempted = total_credits
        
        if total_credits > 0:
            self.semester_gpa = round(total_points / total_credits, 2)
        else:
            self.semester_gpa = 0.00
        
        return self.semester_gpa
    
    def calculate_cumulative_gpa(self):
        """Calculate cumulative GPA from all semesters."""
        all_grades = StudentGrade.objects.filter(student=self.student)
        
        total_points = 0
        total_credits = 0
        
        for grade in all_grades:
            if grade.letter_grade not in ['F']:
                total_points += float(grade.grade_points) * grade.course.credits
                total_credits += grade.course.credits
                self.cumulative_credits_earned += grade.course.credits
            self.cumulative_credits_attempted += grade.course.credits
        
        if total_credits > 0:
            self.cumulative_gpa = round(total_points / total_credits, 2)
        else:
            self.cumulative_gpa = 0.00
        
        return self.cumulative_gpa
    
    def determine_academic_standing(self):
        """Determine academic standing based on GPA."""
        if self.semester_gpa >= 3.70:
            self.academic_standing = 'deans_list'
        elif self.semester_gpa >= 3.00:
            self.academic_standing = 'excellent'
        elif self.semester_gpa >= 2.00:
            self.academic_standing = 'good'
        elif self.semester_gpa >= 1.00:
            self.academic_standing = 'probation'
        else:
            self.academic_standing = 'suspension'
        
        return self.academic_standing


class GradeChangeRequest(models.Model):
    """Request to change a grade (with audit trail)."""
    
    grade = models.ForeignKey(
        StudentGrade,
        on_delete=models.CASCADE,
        related_name='change_requests'
    )
    
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='grade_change_requests'
    )
    
    original_grade = models.CharField(max_length=3)
    requested_grade = models.CharField(max_length=3)
    
    reason = models.TextField()
    supporting_documents = models.FileField(
        upload_to='grade_changes/',
        blank=True
    )
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_grade_changes'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Grade Change: {self.grade} - {self.original_grade} to {self.requested_grade}"
