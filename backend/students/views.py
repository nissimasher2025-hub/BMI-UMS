from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from django.shortcuts import get_object_or_404
from .models import CourseEnrollment, Attendance
from .serializers import (
    CourseEnrollmentSerializer,
    CourseEnrollmentCreateSerializer,
    AttendanceSerializer,
    AttendanceCreateSerializer,
    StudentDashboardSerializer,
)
from core.models import StudentProfile


class StudentDashboardView(APIView):
    """Get student dashboard data."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if not user.is_student:
            return Response(
                {'error': 'Only students can access the dashboard'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            profile = user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get current enrollments
        current_enrollments = CourseEnrollment.objects.filter(
            student=profile
        ).order_by('-year', '-semester')[:5]
        
        data = {
            'profile': profile,
            'current_enrollments': current_enrollments,
        }
        
        serializer = StudentDashboardSerializer(data)
        return Response(serializer.data)


class CourseEnrollmentListView(generics.ListCreateAPIView):
    """List and create course enrollments."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CourseEnrollmentCreateSerializer
        return CourseEnrollmentSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_student and hasattr(user, 'student_profile'):
            return CourseEnrollment.objects.filter(student=user.student_profile)
        
        # Faculty can see enrollments for their courses
        if user.is_faculty:
            # Return enrollments for courses taught by this faculty
            return CourseEnrollment.objects.filter(course__instructor=user)
        
        # Admin can see all
        return CourseEnrollment.objects.all()
    
    def perform_create(self, serializer):
        user = self.request.user
        if user.is_student and hasattr(user, 'student_profile'):
            serializer.save(student=user.student_profile)
        else:
            serializer.save()


class CourseEnrollmentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a course enrollment."""
    queryset = CourseEnrollment.objects.all()
    serializer_class = CourseEnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]


class AttendanceListView(generics.ListCreateAPIView):
    """List and create attendance records."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AttendanceCreateSerializer
        return AttendanceSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_student and hasattr(user, 'student_profile'):
            return Attendance.objects.filter(student=user.student_profile)
        
        if user.is_faculty:
            return Attendance.objects.filter(course__instructor=user)
        
        return Attendance.objects.all()
    
    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class StudentTranscriptView(APIView):
    """Get student transcript data."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if not user.is_student:
            return Response(
                {'error': 'Only students can access their transcript'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        try:
            profile = user.student_profile
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        enrollments = CourseEnrollment.objects.filter(
            student=profile
        ).select_related('course')
        
        # Group by semester/year
        semesters = {}
        for enrollment in enrollments:
            key = f"{enrollment.semester} {enrollment.year}"
            if key not in semesters:
                semesters[key] = {
                    'semester': enrollment.semester,
                    'year': enrollment.year,
                    'courses': [],
                    'total_credits': 0,
                    'total_points': 0,
                }
            
            semesters[key]['courses'].append({
                'course_code': enrollment.course.code,
                'course_name': enrollment.course.name,
                'credits': enrollment.course.credits,
                'grade': enrollment.grade,
                'grade_points': enrollment.grade_points,
            })
            
            if enrollment.course.credits and enrollment.grade_points:
                semesters[key]['total_credits'] += enrollment.course.credits
                semesters[key]['total_points'] += enrollment.course.credits * float(enrollment.grade_points)
        
        # Calculate GPA for each semester
        for key, semester in semesters.items():
            if semester['total_credits'] > 0:
                semester['gpa'] = semester['total_points'] / semester['total_credits']
            else:
                semester['gpa'] = 0.0
        
        return Response({
            'student': {
                'id': profile.student_id,
                'name': user.get_full_name(),
                'program': profile.program,
                'department': profile.department,
            },
            'semesters': list(semesters.values()),
            'cumulative_gpa': profile.gpa,
        })
