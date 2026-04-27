from rest_framework import serializers
from .models import CourseSession, AttendanceRecord, AttendancePolicy, AttendanceReport
from core.serializers import StudentProfileSerializer
from courses_exams.serializers import CourseSerializer


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(
        source='student.user.get_full_name', read_only=True
    )
    student_id = serializers.CharField(
        source='student.student_id', read_only=True
    )
    session_title = serializers.CharField(
        source='session.title', read_only=True
    )
    
    class Meta:
        model = AttendanceRecord
        fields = [
            'id', 'session', 'student', 'student_name', 'student_id',
            'session_title', 'status', 'check_in_time', 'check_out_time',
            'minutes_late', 'verified_by', 'remarks', 'created_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class CourseSessionSerializer(serializers.ModelSerializer):
    course_details = CourseSerializer(source='course', read_only=True)
    attendance_count = serializers.SerializerMethodField()
    attendance_stats = serializers.SerializerMethodField()
    
    class Meta:
        model = CourseSession
        fields = [
            'id', 'course', 'course_details', 'instructor', 'title',
            'description', 'date', 'start_time', 'end_time', 'venue',
            'is_online', 'meeting_link', 'attendance_method', 'qr_code_token',
            'qr_code_expires', 'status', 'duration_minutes',
            'attendance_count', 'attendance_stats', 'created_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'qr_code_token']
    
    def get_attendance_count(self, obj):
        return obj.attendance_records.filter(status='present').count()
    
    def get_attendance_stats(self, obj):
        total = obj.attendance_records.count()
        if total == 0:
            return {}
        
        present = obj.attendance_records.filter(status='present').count()
        absent = obj.attendance_records.filter(status='absent').count()
        late = obj.attendance_records.filter(status='late').count()
        excused = obj.attendance_records.filter(status='excused').count()
        
        return {
            'total_students': total,
            'present': present,
            'absent': absent,
            'late': late,
            'excused': excused,
            'attendance_rate': round((present + late) / total * 100, 2)
        }


class AttendanceCheckInSerializer(serializers.Serializer):
    """Serializer for QR code check-in."""
    qr_token = serializers.CharField(max_length=64)
    student_id = serializers.CharField(max_length=20)
    device_info = serializers.CharField(required=False, allow_blank=True)


class BulkAttendanceSerializer(serializers.Serializer):
    """Serializer for bulk attendance marking."""
    session_id = serializers.IntegerField()
    attendance_data = serializers.ListField(
        child=serializers.DictField(
            child=serializers.CharField()
        )
    )


class AttendancePolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendancePolicy
        fields = '__all__'


class AttendanceReportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(
        source='generated_by.get_full_name', read_only=True
    )
    
    class Meta:
        model = AttendanceReport
        fields = [
            'id', 'report_type', 'title', 'course', 'student',
            'date_from', 'date_to', 'total_sessions', 'total_students',
            'average_attendance', 'pdf_file', 'excel_file',
            'generated_by', 'generated_by_name', 'generated_at'
        ]
