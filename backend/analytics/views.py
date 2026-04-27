"""
Analytics Dashboard API Views
"""
from datetime import datetime, timedelta
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from core.models import StudentProfile, CustomUser
from admissions.models import AdmissionApplication
from finance.models import Payment, Invoice
from attendance.models import AttendanceRecord, CourseSession
from courses_exams.grading_models import StudentGrade
from .models import DashboardWidget, AnalyticsReport
from .serializers import DashboardWidgetSerializer, AnalyticsReportSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_overview(request):
    """Get dashboard overview statistics."""
    today = timezone.now().date()
    start_of_month = today.replace(day=1)
    start_of_year = today.replace(month=1, day=1)
    
    # Student statistics
    total_students = StudentProfile.objects.count()
    new_students_month = StudentProfile.objects.filter(
        created_at__date__gte=start_of_month
    ).count()
    
    # Application statistics
    total_applications = AdmissionApplication.objects.count()
    pending_applications = AdmissionApplication.objects.filter(
        status='submitted'
    ).count()
    
    # Financial statistics
    total_revenue = Payment.objects.filter(
        status='completed'
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    monthly_revenue = Payment.objects.filter(
        status='completed',
        created_at__date__gte=start_of_month
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Attendance statistics
    today_sessions = CourseSession.objects.filter(date=today).count()
    
    # Recent attendance rate
    recent_records = AttendanceRecord.objects.filter(
        created_at__date__gte=today - timedelta(days=7)
    )
    total_records = recent_records.count()
    present_records = recent_records.filter(
        status__in=['present', 'late']
    ).count()
    attendance_rate = (present_records / total_records * 100) if total_records > 0 else 0
    
    # Grade statistics
    avg_grade = StudentGrade.objects.filter(
        is_published=True
    ).aggregate(avg=Avg('total_percentage'))['avg'] or 0
    
    return Response({
        'students': {
            'total': total_students,
            'new_this_month': new_students_month,
            'growth_rate': round((new_students_month / total_students * 100), 2) if total_students > 0 else 0
        },
        'applications': {
            'total': total_applications,
            'pending': pending_applications
        },
        'finance': {
            'total_revenue': float(total_revenue),
            'monthly_revenue': float(monthly_revenue),
            'currency': 'USD'
        },
        'attendance': {
            'today_sessions': today_sessions,
            'weekly_rate': round(attendance_rate, 2)
        },
        'academics': {
            'average_grade': round(float(avg_grade), 2)
        },
        'timestamp': timezone.now().isoformat()
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def enrollment_trends(request):
    """Get enrollment trends over time."""
    months = int(request.query_params.get('months', 12))
    
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=30*months)
    
    # Generate monthly data
    data = []
    current = start_date
    
    while current <= end_date:
        month_end = (current.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        
        count = StudentProfile.objects.filter(
            created_at__date__lte=month_end,
            created_at__date__gte=current
        ).count()
        
        data.append({
            'month': current.strftime('%Y-%m'),
            'label': current.strftime('%b %Y'),
            'enrollments': count
        })
        
        current = month_end + timedelta(days=1)
    
    return Response({
        'trend_data': data,
        'total_period': sum(d['enrollments'] for d in data)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def revenue_analytics(request):
    """Get revenue analytics."""
    period = request.query_params.get('period', 'monthly')
    
    end_date = timezone.now().date()
    
    if period == 'monthly':
        start_date = end_date - timedelta(days=365)
        payments = Payment.objects.filter(
            status='completed',
            created_at__date__gte=start_date
        )
        
        # Group by month
        data = {}
        for payment in payments:
            month_key = payment.created_at.strftime('%Y-%m')
            if month_key not in data:
                data[month_key] = {'month': month_key, 'revenue': 0, 'count': 0}
            data[month_key]['revenue'] += float(payment.amount)
            data[month_key]['count'] += 1
        
        result = sorted(data.values(), key=lambda x: x['month'])
        
    elif period == 'daily':
        start_date = end_date - timedelta(days=30)
        payments = Payment.objects.filter(
            status='completed',
            created_at__date__gte=start_date
        )
        
        data = {}
        for payment in payments:
            date_key = payment.created_at.strftime('%Y-%m-%d')
            if date_key not in data:
                data[date_key] = {'date': date_key, 'revenue': 0, 'count': 0}
            data[date_key]['revenue'] += float(payment.amount)
            data[date_key]['count'] += 1
        
        result = sorted(data.values(), key=lambda x: x['date'])
    
    total_revenue = sum(d['revenue'] for d in result)
    total_transactions = sum(d['count'] for d in result)
    
    return Response({
        'period': period,
        'data': result,
        'summary': {
            'total_revenue': total_revenue,
            'total_transactions': total_transactions,
            'average_transaction': round(total_revenue / total_transactions, 2) if total_transactions > 0 else 0
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def program_distribution(request):
    """Get student distribution by program."""
    distribution = StudentProfile.objects.values(
        'program'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    return Response({
        'distribution': list(distribution),
        'total': sum(d['count'] for d in distribution)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def attendance_heatmap(request):
    """Get attendance heatmap data."""
    days = int(request.query_params.get('days', 30))
    
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    records = AttendanceRecord.objects.filter(
        session__date__gte=start_date,
        session__date__lte=end_date
    )
    
    # Group by date
    data = {}
    for record in records:
        date_key = str(record.session.date)
        if date_key not in data:
            data[date_key] = {'date': date_key, 'total': 0, 'present': 0}
        data[date_key]['total'] += 1
        if record.status in ['present', 'late']:
            data[date_key]['present'] += 1
    
    # Calculate rates
    for d in data.values():
        d['rate'] = round(d['present'] / d['total'] * 100, 2) if d['total'] > 0 else 0
    
    return Response({
        'heatmap_data': sorted(data.values(), key=lambda x: x['date']),
        'average_rate': round(
            sum(d['rate'] for d in data.values()) / len(data), 2
        ) if data else 0
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def academic_performance(request):
    """Get academic performance statistics."""
    # GPA distribution
    gpa_ranges = {
        '4.0': 0, '3.5-3.99': 0, '3.0-3.49': 0,
        '2.5-2.99': 0, '2.0-2.49': 0, 'below_2.0': 0
    }
    
    from courses_exams.grading_models import GPACalculation
    
    latest_gpas = GPACalculation.objects.filter(
        academic_standing__in=['excellent', 'good', 'probation', 'deans_list']
    ).order_by('student', '-calculated_at').distinct('student')
    
    for gpa in latest_gpas:
        val = float(gpa.cumulative_gpa)
        if val >= 4.0:
            gpa_ranges['4.0'] += 1
        elif val >= 3.5:
            gpa_ranges['3.5-3.99'] += 1
        elif val >= 3.0:
            gpa_ranges['3.0-3.49'] += 1
        elif val >= 2.5:
            gpa_ranges['2.5-2.99'] += 1
        elif val >= 2.0:
            gpa_ranges['2.0-2.49'] += 1
        else:
            gpa_ranges['below_2.0'] += 1
    
    # Grade distribution
    grades = StudentGrade.objects.filter(is_published=True).values(
        'letter_grade'
    ).annotate(count=Count('id'))
    
    return Response({
        'gpa_distribution': gpa_ranges,
        'grade_distribution': list(grades),
        'total_students_with_gpa': sum(gpa_ranges.values())
    })


class DashboardWidgetViewSet(viewsets.ModelViewSet):
    """Manage dashboard widgets."""
    queryset = DashboardWidget.objects.filter(is_active=True)
    serializer_class = DashboardWidgetSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]


class AnalyticsReportViewSet(viewsets.ModelViewSet):
    """Manage analytics reports."""
    queryset = AnalyticsReport.objects.all()
    serializer_class = AnalyticsReportSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
