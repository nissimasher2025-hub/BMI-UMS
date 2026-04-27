"""
Grading System Serializers
"""
from rest_framework import serializers
from .grading_models import GradeScale, StudentGrade, GPACalculation, GradeChangeRequest
from core.serializers import StudentProfileSerializer
from .serializers import CourseSerializer


class GradeScaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = GradeScale
        fields = '__all__'


class StudentGradeSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student.user.get_full_name', read_only=True
    )
    student_id = serializers.CharField(
        source='student.student_id', read_only=True
    )
    course_code = serializers.CharField(
        source='course.code', read_only=True
    )
    course_name = serializers.CharField(
        source='course.name', read_only=True
    )
    course_credits = serializers.IntegerField(
        source='course.credits', read_only=True
    )
    
    class Meta:
        model = StudentGrade
        fields = [
            'id', 'student', 'student_name', 'student_id',
            'course', 'course_code', 'course_name', 'course_credits',
            'academic_year', 'semester',
            'assignment_score', 'midterm_score', 'final_score',
            'project_score', 'participation_score', 'extra_credit',
            'total_percentage', 'letter_grade', 'grade_points',
            'is_published', 'published_at', 'remarks',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'total_percentage', 'letter_grade', 'grade_points',
            'created_at', 'updated_at'
        ]


class GPACalculationSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student.user.get_full_name', read_only=True
    )
    student_id = serializers.CharField(
        source='student.student_id', read_only=True
    )
    
    class Meta:
        model = GPACalculation
        fields = [
            'id', 'student', 'student_name', 'student_id',
            'academic_year', 'semester',
            'semester_gpa', 'cumulative_gpa',
            'semester_credits_attempted', 'semester_credits_earned',
            'cumulative_credits_attempted', 'cumulative_credits_earned',
            'total_courses', 'courses_passed', 'courses_failed',
            'academic_standing', 'calculated_at'
        ]


class GradeChangeRequestSerializer(serializers.ModelSerializer):
    requested_by_name = serializers.CharField(
        source='requested_by.get_full_name', read_only=True
    )
    grade_details = StudentGradeSerializer(
        source='grade', read_only=True
    )
    
    class Meta:
        model = GradeChangeRequest
        fields = [
            'id', 'grade', 'grade_details', 'requested_by', 'requested_by_name',
            'original_grade', 'requested_grade', 'reason',
            'supporting_documents', 'status',
            'reviewed_by', 'reviewed_at', 'review_notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'original_grade', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at'
        ]
    
    def create(self, validated_data):
        # Store original grade
        if 'grade' in validated_data:
            validated_data['original_grade'] = validated_data['grade'].letter_grade
        return super().create(validated_data)
