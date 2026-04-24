from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Extended User model with role-based access control."""
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('student', 'Student'),
        ('faculty', 'Faculty'),
        ('finance', 'Finance Officer'),
        ('library', 'Library Staff'),
    ]
    
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='student',
        help_text='User role in the university system'
    )
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True)
    
    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_admin(self):
        return self.role == 'admin' or self.is_superuser
    
    @property
    def is_student(self):
        return self.role == 'student'
    
    @property
    def is_faculty(self):
        return self.role == 'faculty'
    
    @property
    def is_finance(self):
        return self.role == 'finance'
    
    @property
    def is_library(self):
        return self.role == 'library'


class StudentProfile(models.Model):
    """Extended profile information for students."""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('graduated', 'Graduated'),
        ('suspended', 'Suspended'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='student_profile'
    )
    student_id = models.CharField(max_length=20, unique=True)
    admission_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        help_text='Original admission number (e.g., ZAM-BA226-001)'
    )
    program = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    enrollment_date = models.DateField(auto_now_add=True)
    expected_graduation = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='active'
    )
    gpa = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        null=True, 
        blank=True
    )
    
    class Meta:
        verbose_name = 'Student Profile'
        verbose_name_plural = 'Student Profiles'
        ordering = ['-enrollment_date']
    
    def __str__(self):
        return f"{self.student_id} - {self.user.get_full_name()}"


class FacultyProfile(models.Model):
    """Extended profile information for faculty members."""
    
    DESIGNATION_CHOICES = [
        ('lecturer', 'Lecturer'),
        ('assistant_professor', 'Assistant Professor'),
        ('associate_professor', 'Associate Professor'),
        ('professor', 'Professor'),
        ('head_of_department', 'Head of Department'),
        ('dean', 'Dean'),
    ]
    
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        related_name='faculty_profile'
    )
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=100)
    designation = models.CharField(
        max_length=30, 
        choices=DESIGNATION_CHOICES, 
        default='lecturer'
    )
    joining_date = models.DateField(auto_now_add=True)
    specialization = models.CharField(max_length=200, blank=True)
    qualifications = models.TextField(blank=True)
    office_location = models.CharField(max_length=100, blank=True)
    
    class Meta:
        verbose_name = 'Faculty Profile'
        verbose_name_plural = 'Faculty Profiles'
        ordering = ['department', 'user__last_name']
    
    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"
