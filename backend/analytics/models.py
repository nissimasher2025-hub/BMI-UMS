from django.db import models
from django.conf import settings


class DashboardWidget(models.Model):
    """Configurable dashboard widgets."""
    
    WIDGET_TYPES = [
        ('stats', 'Statistics Cards'),
        ('line_chart', 'Line Chart'),
        ('bar_chart', 'Bar Chart'),
        ('pie_chart', 'Pie Chart'),
        ('table', 'Data Table'),
        ('progress', 'Progress Indicators'),
    ]
    
    DATA_SOURCES = [
        ('students', 'Students'),
        ('courses', 'Courses'),
        ('finance', 'Finance'),
        ('attendance', 'Attendance'),
        ('grades', 'Grades'),
        ('admissions', 'Admissions'),
    ]
    
    name = models.CharField(max_length=100)
    widget_type = models.CharField(max_length=20, choices=WIDGET_TYPES)
    data_source = models.CharField(max_length=20, choices=DATA_SOURCES)
    
    # Configuration
    config = models.JSONField(default=dict)
    
    # Position
    row = models.PositiveIntegerField(default=1)
    column = models.PositiveIntegerField(default=1)
    width = models.PositiveIntegerField(default=6)
    height = models.PositiveIntegerField(default=4)
    
    # Visibility
    is_active = models.BooleanField(default=True)
    roles = models.JSONField(default=list, help_text="Roles that can see this widget")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['row', 'column']


class AnalyticsReport(models.Model):
    """Saved analytics reports."""
    
    REPORT_TYPES = [
        ('enrollment', 'Enrollment Report'),
        ('financial', 'Financial Report'),
        ('academic', 'Academic Performance'),
        ('attendance', 'Attendance Report'),
        ('custom', 'Custom Report'),
    ]
    
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    
    # Filters
    date_from = models.DateField()
    date_to = models.DateField()
    program = models.CharField(max_length=100, blank=True)
    department = models.CharField(max_length=100, blank=True)
    
    # Report data
    report_data = models.JSONField()
    chart_data = models.JSONField(default=dict)
    
    # Export files
    pdf_file = models.FileField(upload_to='analytics/reports/', blank=True)
    excel_file = models.FileField(upload_to='analytics/reports/', blank=True)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='analytics_reports'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
