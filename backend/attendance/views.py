import uuid
from datetime import datetime, timedelta

from django.shortcuts import get_object_or_404
from django.db.models import Count, Q, Avg
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response

from core.models import StudentProfile
from courses_exams.models import Course
from .models import CourseSession, AttendanceRecord, AttendancePolicy, AttendanceReport
from .serializers import (
    CourseSessionSerializer, AttendanceRecordSerializer,
    AttendancePolicySerializer, AttendanceReportSerializer,
    AttendanceCheckInSerializer, BulkAttendanceSerializer
)
from .permissions import IsInstructorOrAdmin, IsStudentOrInstructorOrAdmin


class CourseSessionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing course sessions."""
    queryset = CourseSession.objects.all()
    serializer_class = CourseSessionSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['course', 'instructor', 'status', 'date']
    ordering_fields = ['date', 'start_time', 'created_at']
    ordering = ['-date', '-start_time']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsInstructorOrAdmin()]
        return [IsAuthenticated()]
    
    def perform_create(self, serializer):
        session = serializer.save()
        # Auto-create attendance records for enrolled students
        self._create_attendance_records(session)
    
    def _create_attendance_records(self, session):
        """Create empty attendance records for all enrolled students."""
        # Get students enrolled in this course
        enrolled_students = StudentProfile.objects.filter(
            enrollments__course=session.course,
            enrollments__status='active'
        ).distinct()
        
        for student in enrolled_students:
            AttendanceRecord.objects.get_or_create(
                session=session,
                student=student,
                defaults={'status': 'absent'}
            )
    
    @action(detail=True, methods=['post'])
    def generate_qr(self, request, pk=None):
        """Generate QR code for attendance."""
        session = self.get_object()
        
        # Generate token
        session.qr_code_token = uuid.uuid4().hex[:32]
        session.qr_code_expires = timezone.now() + timedelta(minutes=15)
        session.save()
        
        return Response({
            'qr_token': session.qr_code_token,
            'expires_at': session.qr_code_expires,
            'session_id': session.id
        })
    
    @action(detail=True, methods=['get'])
    def attendance_list(self, request, pk=None):
        """Get all attendance records for a session."""
        session = self.get_object()
        records = AttendanceRecord.objects.filter(session=session)
        serializer = AttendanceRecordSerializer(records, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def bulk_mark(self, request, pk=None):
        """Bulk mark attendance for students."""
        session = self.get_object()
        data = request.data.get('attendance', [])
        
        updated_count = 0
        for item in data:
            student_id = item.get('student_id')
            status = item.get('status')
            
            try:
                record = AttendanceRecord.objects.get(
                    session=session,
                    student__student_id=student_id
                )
                record.status = status
                record.verified_by = 'manual'
                record.verified_by_user = request.user
                if status in ['present', 'late']:
                    record.check_in_time = timezone.now()
                record.save()
                updated_count += 1
            except AttendanceRecord.DoesNotExist:
                continue
        
        return Response({
            'message': f'Updated {updated_count} attendance records'
        })


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for attendance records."""
    queryset = AttendanceRecord.objects.all()
    serializer_class = AttendanceRecordSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['session', 'student', 'status']
    ordering_fields = ['created_at', 'check_in_time']
    ordering = ['-created_at']
    
    def get_permissions(self):
        return [IsAuthenticated(), IsStudentOrInstructorOrAdmin()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Admin sees all
        if user.is_staff or user.is_superuser:
            return AttendanceRecord.objects.all()
        
        # Instructor sees their course attendance
        if hasattr(user, 'faculty_profile'):
            return AttendanceRecord.objects.filter(
                session__instructor=user
            )
        
        # Student sees only their own
        if hasattr(user, 'student_profile'):
            return AttendanceRecord.objects.filter(
                student=user.student_profile
            )
        
        return AttendanceRecord.objects.none()
    
    @action(detail=False, methods=['post'])
    def qr_checkin(self, request):
        """Check in using QR code."""
        serializer = AttendanceCheckInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        qr_token = serializer.validated_data['qr_token']
        student_id = serializer.validated_data['student_id']
        device_info = serializer.validated_data.get('device_info', '')
        
        # Find session by QR token
        try:
            session = CourseSession.objects.get(
                qr_code_token=qr_token,
                qr_code_expires__gt=timezone.now()
            )
        except CourseSession.DoesNotExist:
            return Response(
                {'error': 'Invalid or expired QR code'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Find student
        try:
            student = StudentProfile.objects.get(student_id=student_id)
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get or create attendance record
        record, created = AttendanceRecord.objects.get_or_create(
            session=session,
            student=student
        )
        
        # Check if already marked present
        if record.status == 'present':
            return Response(
                {'message': 'Already checked in', 'record': AttendanceRecordSerializer(record).data}
            )
        
        # Calculate if late
        now = timezone.now()
        session_start = datetime.combine(session.date, session.start_time)
        
        # Get policy for late threshold
        try:
            policy = AttendancePolicy.objects.get(course=session.course)
            late_threshold = policy.late_threshold_minutes
        except AttendancePolicy.DoesNotExist:
            late_threshold = 15
        
        # Check if late
        if now.time() > session.start_time:
            minutes_diff = (now.replace(tzinfo=None) - session_start).total_seconds() / 60
            if minutes_diff > late_threshold:
                record.status = 'late'
                record.minutes_late = int(minutes_diff)
            else:
                record.status = 'present'
        else:
            record.status = 'present'
        
        record.check_in_time = now
        record.verified_by = 'qr_scan'
        record.device_info = device_info
        record.save()
        
        return Response({
            'message': 'Check-in successful',
            'status': record.status,
            'record': AttendanceRecordSerializer(record).data
        })


class AttendancePolicyViewSet(viewsets.ModelViewSet):
    """ViewSet for attendance policies."""
    queryset = AttendancePolicy.objects.all()
    serializer_class = AttendancePolicySerializer
    permission_classes = [IsAuthenticated, IsInstructorOrAdmin]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['course']


class AttendanceReportViewSet(viewsets.ModelViewSet):
    """ViewSet for attendance reports."""
    queryset = AttendanceReport.objects.all()
    serializer_class = AttendanceReportSerializer
    permission_classes = [IsAuthenticated, IsInstructorOrAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['report_type', 'course', 'generated_by']
    ordering = ['-generated_at']
    
    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user)
    
    @action(detail=False, methods=['post'])
    def generate_report(self, request):
        """Generate custom attendance report."""
        report_type = request.data.get('report_type')
        course_id = request.data.get('course_id')
        date_from = request.data.get('date_from')
        date_to = request.data.get('date_to')
        
        # Build query
        sessions = CourseSession.objects.filter(
            date__gte=date_from,
            date__lte=date_to
        )
        
        if course_id:
            sessions = sessions.filter(course_id=course_id)
        
        # Calculate stats
        total_sessions = sessions.count()
        all_records = AttendanceRecord.objects.filter(session__in=sessions)
        total_students = all_records.values('student').distinct().count()
        
        present_count = all_records.filter(status__in=['present', 'late']).count()
        total_count = all_records.count()
        avg_attendance = (present_count / total_count * 100) if total_count > 0 else 0
        
        # Create report data
        report_data = {
            'report_type': report_type,
            'date_range': {'from': date_from, 'to': date_to},
            'summary': {
                'total_sessions': total_sessions,
                'total_students': total_students,
                'average_attendance': round(avg_attendance, 2),
                'present_count': present_count,
                'absent_count': all_records.filter(status='absent').count(),
                'late_count': all_records.filter(status='late').count(),
                'excused_count': all_records.filter(status='excused').count(),
            }
        }
        
        report = AttendanceReport.objects.create(
            report_type=report_type,
            title=f"{report_type.title()} Report - {date_from} to {date_to}",
            course_id=course_id if course_id else None,
            date_from=date_from,
            date_to=date_to,
            report_data=report_data,
            total_sessions=total_sessions,
            total_students=total_students,
            average_attendance=avg_attendance,
            generated_by=request.user
        )
        
        return Response(
            AttendanceReportSerializer(report).data,
            status=status.HTTP_201_CREATED
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_attendance_summary(request, student_id=None):
    """Get attendance summary for a student."""
    if student_id and request.user.is_staff:
        student = get_object_or_404(StudentProfile, student_id=student_id)
    else:
        student = request.user.student_profile
    
    records = AttendanceRecord.objects.filter(student=student)
    
    total = records.count()
    if total == 0:
        return Response({'message': 'No attendance records found'})
    
    present = records.filter(status='present').count()
    late = records.filter(status='late').count()
    absent = records.filter(status='absent').count()
    excused = records.filter(status='excused').count()
    
    attendance_rate = ((present + late) / total * 100) if total > 0 else 0
    
    # Course-wise breakdown
    course_stats = []
    courses = Course.objects.filter(
        sessions__attendance_records__student=student
    ).distinct()
    
    for course in courses:
        course_records = records.filter(session__course=course)
        c_total = course_records.count()
        c_present = course_records.filter(status__in=['present', 'late']).count()
        c_rate = (c_present / c_total * 100) if c_total > 0 else 0
        
        course_stats.append({
            'course_code': course.code,
            'course_name': course.name,
            'total_sessions': c_total,
            'attendance_rate': round(c_rate, 2)
        })
    
    return Response({
        'student_id': student.student_id,
        'student_name': student.user.get_full_name(),
        'overall_stats': {
            'total_sessions': total,
            'present': present,
            'late': late,
            'absent': absent,
            'excused': excused,
            'attendance_rate': round(attendance_rate, 2)
        },
        'course_breakdown': course_stats
    })
