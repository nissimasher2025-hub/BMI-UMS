from rest_framework import serializers
from .models import Transcript, Certificate, TranscriptRequest
from core.serializers import StudentProfileSerializer


class TranscriptSerializer(serializers.ModelSerializer):
    """Serializer for transcripts."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    student = StudentProfileSerializer(read_only=True)
    generated_by_name = serializers.CharField(source='generated_by.get_full_name', read_only=True)
    verified_by_name = serializers.CharField(source='verified_by.get_full_name', read_only=True)
    
    class Meta:
        model = Transcript
        fields = [
            'id', 'student', 'transcript_number', 'academic_year', 'semester',
            'cgpa', 'total_credits', 'status', 'status_display', 'pdf_file',
            'generated_at', 'generated_by', 'generated_by_name',
            'verified_at', 'verified_by', 'verified_by_name', 'notes'
        ]
        read_only_fields = ['id', 'generated_at', 'verified_at']


class TranscriptGenerateSerializer(serializers.Serializer):
    """Serializer for generating a new transcript."""
    student_id = serializers.CharField(required=True)
    academic_year = serializers.CharField(required=True)
    semester = serializers.CharField(required=False, allow_blank=True)
    include_all_courses = serializers.BooleanField(default=True)
    
    def validate_student_id(self, value):
        from core.models import StudentProfile
        try:
            StudentProfile.objects.get(student_id=value)
        except StudentProfile.DoesNotExist:
            raise serializers.ValidationError("Student not found")
        return value


class CertificateSerializer(serializers.ModelSerializer):
    """Serializer for certificates."""
    certificate_type_display = serializers.CharField(source='get_certificate_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    student = StudentProfileSerializer(read_only=True)
    
    class Meta:
        model = Certificate
        fields = [
            'id', 'student', 'certificate_type', 'certificate_type_display',
            'certificate_number', 'title', 'description', 'issue_date',
            'expiry_date', 'status', 'status_display', 'pdf_file',
            'generated_at', 'verified_at'
        ]
        read_only_fields = ['id', 'generated_at', 'verified_at']


class TranscriptRequestSerializer(serializers.ModelSerializer):
    """Serializer for transcript requests."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    student = StudentProfileSerializer(read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    
    class Meta:
        model = TranscriptRequest
        fields = [
            'id', 'student', 'purpose', 'copies_required', 'status', 'status_display',
            'delivery_address', 'contact_phone', 'requested_at', 'processed_at',
            'processed_by', 'processed_by_name', 'fee_paid', 'fee_amount', 'notes'
        ]
        read_only_fields = ['id', 'requested_at', 'processed_at']


class TranscriptRequestCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating transcript requests."""
    
    class Meta:
        model = TranscriptRequest
        fields = ['purpose', 'copies_required', 'delivery_address', 'contact_phone']
    
    def create(self, validated_data):
        user = self.context['request'].user
        if hasattr(user, 'student_profile'):
            validated_data['student'] = user.student_profile
            validated_data['fee_amount'] = 10.00 * validated_data.get('copies_required', 1)
        return super().create(validated_data)


class CertificateGenerateSerializer(serializers.Serializer):
    """Serializer for generating a new certificate with security features."""
    
    student_id = serializers.CharField(required=True)
    certificate_type = serializers.ChoiceField(
        choices=['degree', 'completion', 'achievement', 'transcript', 'other']
    )
    title = serializers.CharField(required=True, max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    issue_date = serializers.DateField(required=True)
    expiry_date = serializers.DateField(required=False, allow_null=True)
    
    # Security options
    include_qr_code = serializers.BooleanField(default=True)
    include_watermark = serializers.BooleanField(default=True)
    include_guilloche = serializers.BooleanField(default=True)
    include_signature = serializers.BooleanField(default=True)
    
    def validate_student_id(self, value):
        from core.models import StudentProfile
        try:
            StudentProfile.objects.get(student_id=value)
        except StudentProfile.DoesNotExist:
            raise serializers.ValidationError("Student not found")
        return value
