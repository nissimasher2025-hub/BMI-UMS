"""
Grading System API Views
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

from .grading_models import (
    GradeScale, StudentGrade, GPACalculation, GradeChangeRequest
)
from .serializers_grading import (
    GradeScaleSerializer, StudentGradeSerializer,
    GPACalculationSerializer, GradeChangeRequestSerializer
)


class GradeScaleViewSet(viewsets.ModelViewSet):
    queryset = GradeScale.objects.all()
    serializer_class = GradeScaleSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]


class StudentGradeViewSet(viewsets.ModelViewSet):
    queryset = StudentGrade.objects.all()
    serializer_class = StudentGradeSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'course', 'academic_year', 'semester', 'letter_grade']
    ordering_fields = ['total_percentage', 'created_at']
    ordering = ['-created_at']
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsAdminUser()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_staff or user.is_superuser:
            return StudentGrade.objects.all()
        
        # Instructors see grades for their courses
        if hasattr(user, 'faculty_profile'):
            return StudentGrade.objects.filter(course__instructor=user)
        
        # Students see only their own grades
        if hasattr(user, 'student_profile'):
            return StudentGrade.objects.filter(
                student=user.student_profile,
                is_published=True
            )
        
        return StudentGrade.objects.none()
    
    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        """Publish grade to student."""
        grade = self.get_object()
        grade.is_published = True
        grade.save()
        return Response({'status': 'Grade published'})
    
    @action(detail=True, methods=['post'])
    def calculate(self, request, pk=None):
        """Recalculate grade."""
        grade = self.get_object()
        grade.calculate_grade()
        grade.save()
        return Response({
            'percentage': grade.total_percentage,
            'letter_grade': grade.letter_grade,
            'grade_points': grade.grade_points
        })


class GPACalculationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = GPACalculation.objects.all()
    serializer_class = GPACalculationSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['student', 'academic_year', 'semester', 'academic_standing']
    ordering = ['-academic_year', '-semester']
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_staff or user.is_superuser:
            return GPACalculation.objects.all()
        
        if hasattr(user, 'student_profile'):
            return GPACalculation.objects.filter(student=user.student_profile)
        
        return GPACalculation.objects.none()


class GradeChangeRequestViewSet(viewsets.ModelViewSet):
    queryset = GradeChangeRequest.objects.all()
    serializer_class = GradeChangeRequestSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'requested_by', 'reviewed_by']
    ordering = ['-created_at']
    
    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve grade change request."""
        if not request.user.is_staff:
            return Response(
                {'error': 'Only admin can approve'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        change_request = self.get_object()
        change_request.status = 'approved'
        change_request.reviewed_by = request.user
        change_request.reviewed_at = timezone.now()
        change_request.save()
        
        # Update the actual grade
        grade = change_request.grade
        grade.letter_grade = change_request.requested_grade
        grade.save()
        
        return Response({'status': 'Grade change approved'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject grade change request."""
        if not request.user.is_staff:
            return Response(
                {'error': 'Only admin can reject'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        change_request = self.get_object()
        change_request.status = 'rejected'
        change_request.reviewed_by = request.user
        change_request.reviewed_at = timezone.now()
        change_request.review_notes = request.data.get('notes', '')
        change_request.save()
        
        return Response({'status': 'Grade change rejected'})


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def calculate_all_gpas(request):
    """Calculate GPA for all students in a semester."""
    academic_year = request.data.get('academic_year')
    semester = request.data.get('semester')
    
    if not academic_year or not semester:
        return Response(
            {'error': 'academic_year and semester required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from core.models import StudentProfile
    students = StudentProfile.objects.all()
    
    calculated = 0
    for student in students:
        gpa_record, created = GPACalculation.objects.get_or_create(
            student=student,
            academic_year=academic_year,
            semester=semester
        )
        
        gpa_record.calculate_semester_gpa()
        gpa_record.calculate_cumulative_gpa()
        gpa_record.determine_academic_standing()
        gpa_record.save()
        
        calculated += 1
    
    return Response({
        'message': f'Calculated GPA for {calculated} students',
        'academic_year': academic_year,
        'semester': semester
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def student_grade_summary(request, student_id=None):
    """Get comprehensive grade summary for a student."""
    from django.shortcuts import get_object_or_404
    from core.models import StudentProfile
    from django.db.models import Avg, Sum, Count
    
    if student_id and request.user.is_staff:
        student = get_object_or_404(StudentProfile, student_id=student_id)
    else:
        student = request.user.student_profile
    
    # Current semester grades
    current_grades = StudentGrade.objects.filter(
        student=student,
        is_published=True
    ).select_related('course')
    
    # GPA history
    gpa_history = GPACalculation.objects.filter(
        student=student
    ).order_by('academic_year', 'semester')
    
    # Calculate overall stats
    all_grades = StudentGrade.objects.filter(student=student, is_published=True)
    
    total_credits = sum(g.course.credits for g in all_grades)
    earned_credits = sum(
        g.course.credits for g in all_grades 
        if g.letter_grade not in ['F']
    )
    
    # Average GPA
    avg_gpa = gpa_history.aggregate(Avg('semester_gpa'))['semester_gpa__avg'] or 0
    
    return Response({
        'student_id': student.student_id,
        'student_name': student.user.get_full_name(),
        'current_semester': {
            'grades': StudentGradeSerializer(current_grades, many=True).data
        },
        'gpa_history': GPACalculationSerializer(gpa_history, many=True).data,
        'overall_stats': {
            'cumulative_gpa': gpa_history.last().cumulative_gpa if gpa_history.exists() else 0,
            'average_semester_gpa': round(avg_gpa, 2),
            'total_credits_attempted': total_credits,
            'total_credits_earned': earned_credits,
            'completion_rate': round(earned_credits / total_credits * 100, 2) if total_credits > 0 else 0,
            'total_courses': all_grades.count(),
            'courses_passed': all_grades.exclude(letter_grade='F').count(),
            'courses_failed': all_grades.filter(letter_grade='F').count(),
        }
    })
