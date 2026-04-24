from rest_framework import serializers
from .models import Course, Exam, ExamRegistration, CourseSchedule
from core.serializers import CustomUserSerializer, StudentProfileSerializer


class CourseSerializer(serializers.ModelSerializer):
    """Serializer for courses."""
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    instructor_name = serializers.CharField(source='instructor.get_full_name', read_only=True)
    prerequisites_details = serializers.SerializerMethodField()
    
    class Meta:
        model = Course
        fields = [
            'id', 'code', 'name', 'description', 'department', 'program',
            'level', 'level_display', 'credits', 'contact_hours',
            'prerequisites', 'prerequisites_details', 'instructor', 'instructor_name',
            'syllabus', 'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_prerequisites_details(self, obj):
        return [{'id': p.id, 'code': p.code, 'name': p.name} for p in obj.prerequisites.all()]


class CourseScheduleSerializer(serializers.ModelSerializer):
    """Serializer for course schedules."""
    day_display = serializers.CharField(source='get_day_of_week_display', read_only=True)
    course_details = CourseSerializer(source='course', read_only=True)
    
    class Meta:
        model = CourseSchedule
        fields = [
            'id', 'course', 'course_details', 'day_of_week', 'day_display',
            'start_time', 'end_time', 'room', 'semester', 'year'
        ]
        read_only_fields = ['id']


class ExamSerializer(serializers.ModelSerializer):
    """Serializer for exams."""
    exam_type_display = serializers.CharField(source='get_exam_type_display', read_only=True)
    course_details = CourseSerializer(source='course', read_only=True)
    
    class Meta:
        model = Exam
        fields = [
            'id', 'course', 'course_details', 'exam_type', 'exam_type_display',
            'title', 'description', 'max_marks', 'passing_marks', 'weight_percentage',
            'date', 'start_time', 'duration_minutes', 'location',
            'instructions', 'is_published', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ExamRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for exam registrations."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    exam_details = ExamSerializer(source='exam', read_only=True)
    student = StudentProfileSerializer(read_only=True)
    percentage = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    passed = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = ExamRegistration
        fields = [
            'id', 'exam', 'exam_details', 'student', 'status', 'status_display',
            'marks_obtained', 'percentage', 'passed', 'registered_at', 'attended_at'
        ]
        read_only_fields = ['id', 'registered_at', 'percentage', 'passed']


class ExamRegistrationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating exam registrations."""
    
    class Meta:
        model = ExamRegistration
        fields = ['exam']
    
    def validate(self, data):
        user = self.context['request'].user
        
        if not hasattr(user, 'student_profile'):
            raise serializers.ValidationError("Only students can register for exams")
        
        # Check if already registered
        existing = ExamRegistration.objects.filter(
            exam=data['exam'],
            student=user.student_profile
        ).exists()
        
        if existing:
            raise serializers.ValidationError("Already registered for this exam")
        
        return data
    
    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['student'] = user.student_profile
        return super().create(validated_data)


class ExamResultsSerializer(serializers.Serializer):
    """Serializer for bulk exam results entry."""
    exam_id = serializers.IntegerField()
    results = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField(),
            allow_empty=False
        )
    )
    
    def validate_results(self, value):
        for result in value:
            if 'student_id' not in result or 'marks' not in result:
                raise serializers.ValidationError("Each result must have student_id and marks")
        return value
