from rest_framework import generics, permissions, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from .models import Course, Exam, ExamRegistration, CourseSchedule
from .serializers import (
    CourseSerializer,
    CourseScheduleSerializer,
    ExamSerializer,
    ExamRegistrationSerializer,
    ExamRegistrationCreateSerializer,
    ExamResultsSerializer,
)


class CourseViewSet(ModelViewSet):
    """ViewSet for managing courses."""
    queryset = Course.objects.filter(is_active=True)
    serializer_class = CourseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['department', 'program', 'level', 'is_active']
    search_fields = ['code', 'name', 'description']
    ordering_fields = ['code', 'name', 'credits']
    ordering = ['code']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class CourseScheduleViewSet(ModelViewSet):
    """ViewSet for managing course schedules."""
    queryset = CourseSchedule.objects.all()
    serializer_class = CourseScheduleSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['day_of_week', 'semester', 'year', 'course']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class ExamViewSet(ModelViewSet):
    """ViewSet for managing exams."""
    queryset = Exam.objects.filter(is_published=True)
    serializer_class = ExamSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['exam_type', 'course', 'date']
    search_fields = ['title', 'description']
    ordering = ['-date']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students only see published exams
        if user.is_student:
            return Exam.objects.filter(is_published=True)
        
        # Faculty see their course exams + published
        if user.is_faculty:
            return Exam.objects.filter(
                models.Q(course__instructor=user) | models.Q(is_published=True)
            )
        
        # Admin sees all
        return Exam.objects.all()


class ExamRegistrationViewSet(ModelViewSet):
    """ViewSet for managing exam registrations."""
    queryset = ExamRegistration.objects.all()
    serializer_class = ExamRegistrationSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'exam']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ExamRegistrationCreateSerializer
        return ExamRegistrationSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated()]
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students see their own registrations
        if user.is_student and hasattr(user, 'student_profile'):
            return ExamRegistration.objects.filter(student=user.student_profile)
        
        # Faculty see registrations for their course exams
        if user.is_faculty:
            return ExamRegistration.objects.filter(exam__course__instructor=user)
        
        # Admin sees all
        return ExamRegistration.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class ExamResultsView(APIView):
    """View for entering exam results (Faculty/Admin only)."""
    permission_classes = [permissions.IsAdminUser]
    
    def post(self, request):
        serializer = ExamResultsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        exam_id = serializer.validated_data['exam_id']
        results = serializer.validated_data['results']
        
        try:
            exam = Exam.objects.get(id=exam_id)
        except Exam.DoesNotExist:
            return Response(
                {'error': 'Exam not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Verify user is instructor of this course or admin
        if not request.user.is_admin and exam.course.instructor != request.user:
            return Response(
                {'error': 'You can only enter results for your own courses'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        updated = []
        errors = []
        
        for result in results:
            student_id = result.get('student_id')
            marks = result.get('marks')
            
            try:
                registration = ExamRegistration.objects.get(
                    exam=exam,
                    student__student_id=student_id
                )
                registration.marks_obtained = marks
                registration.status = 'completed'
                registration.save()
                updated.append(student_id)
            except ExamRegistration.DoesNotExist:
                errors.append(f"No registration found for student {student_id}")
            except Exception as e:
                errors.append(f"Error updating {student_id}: {str(e)}")
        
        return Response({
            'updated': updated,
            'errors': errors,
            'total_processed': len(results)
        })


class StudentTimetableView(APIView):
    """Get student's weekly timetable."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if not user.is_student:
            return Response(
                {'error': 'Only students can access timetable'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not hasattr(user, 'student_profile'):
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get current enrollments
        from students.models import CourseEnrollment
        enrollments = CourseEnrollment.objects.filter(
            student=user.student_profile
        ).select_related('course')
        
        # Get schedules for enrolled courses
        course_ids = [e.course.id for e in enrollments]
        schedules = CourseSchedule.objects.filter(
            course_id__in=course_ids
        ).select_related('course').order_by('day_of_week', 'start_time')
        
        serializer = CourseScheduleSerializer(schedules, many=True)
        return Response(serializer.data)


# Need to import this for the queryset filter
from django.db import models
