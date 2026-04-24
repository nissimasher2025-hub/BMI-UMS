from rest_framework import serializers
from .models import CourseEnrollment, Attendance
from core.serializers import StudentProfileSerializer, CustomUserSerializer


class CourseEnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for course enrollments."""
    student = StudentProfileSerializer(read_only=True)
    course_details = serializers.SerializerMethodField()
    grade_display = serializers.CharField(source='get_grade_display', read_only=True)
    
    class Meta:
        model = CourseEnrollment
        fields = [
            'id', 'student', 'course', 'course_details', 'semester', 'year',
            'enrolled_at', 'grade', 'grade_display', 'grade_points'
        ]
        read_only_fields = ['id', 'enrolled_at']
    
    def get_course_details(self, obj):
        from courses_exams.serializers import CourseSerializer
        return CourseSerializer(obj.course).data


class CourseEnrollmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating course enrollments."""
    
    class Meta:
        model = CourseEnrollment
        fields = ['course', 'semester', 'year']
    
    def validate(self, data):
        # Check if student is already enrolled
        user = self.context['request'].user
        if hasattr(user, 'student_profile'):
            existing = CourseEnrollment.objects.filter(
                student=user.student_profile,
                course=data['course'],
                semester=data['semester'],
                year=data['year']
            ).exists()
            if existing:
                raise serializers.ValidationError("Already enrolled in this course for this semester")
        return data


class AttendanceSerializer(serializers.ModelSerializer):
    """Serializer for attendance records."""
    student = StudentProfileSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    recorded_by_name = serializers.CharField(source='recorded_by.get_full_name', read_only=True)
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'student', 'course', 'date', 'status', 'status_display',
            'notes', 'recorded_by', 'recorded_by_name', 'recorded_at'
        ]
        read_only_fields = ['id', 'recorded_at']


class AttendanceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating attendance records."""
    
    class Meta:
        model = Attendance
        fields = ['student', 'course', 'date', 'status', 'notes']


class StudentDashboardSerializer(serializers.Serializer):
    """Serializer for student dashboard data."""
    profile = StudentProfileSerializer()
    current_enrollments = CourseEnrollmentSerializer(many=True)
    upcoming_exams = serializers.SerializerMethodField()
    pending_fees = serializers.SerializerMethodField()
    library_borrows = serializers.SerializerMethodField()
    
    def get_upcoming_exams(self, obj):
        # Return upcoming exam registrations
        return []  # Implement based on your exam model
    
    def get_pending_fees(self, obj):
        from finance.serializers import StudentFeeSerializer
        from finance.models import StudentFee
        fees = StudentFee.objects.filter(student=obj['profile'], paid=False)
        return StudentFeeSerializer(fees, many=True).data
    
    def get_library_borrows(self, obj):
        # Return current library borrows
        return []  # Implement based on your library model
