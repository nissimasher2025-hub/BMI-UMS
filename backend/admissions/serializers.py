from rest_framework import serializers
from .models import AdmissionApplication, AdmissionDocument, ProgramIntake


class AdmissionDocumentSerializer(serializers.ModelSerializer):
    """Serializer for admission documents."""
    document_type_display = serializers.CharField(source='get_document_type_display', read_only=True)
    
    class Meta:
        model = AdmissionDocument
        fields = ['id', 'document_type', 'document_type_display', 'file', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']


class AdmissionApplicationSerializer(serializers.ModelSerializer):
    """Serializer for admission applications."""
    program_display = serializers.CharField(source='get_program_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    documents = AdmissionDocumentSerializer(many=True, read_only=True)
    applicant_name = serializers.CharField(source='applicant.get_full_name', read_only=True)
    
    class Meta:
        model = AdmissionApplication
        fields = [
            'id', 'applicant', 'applicant_name', 'full_name', 'email', 'phone',
            'date_of_birth', 'address', 'program', 'program_display', 'intake_semester',
            'intake_year', 'previous_school', 'previous_gpa', 'previous_certificates',
            'status', 'status_display', 'created_at', 'updated_at', 'submitted_at',
            'reviewed_at', 'interview_date', 'interview_notes', 'decision_notes',
            'documents'
        ]
        read_only_fields = [
            'id', 'applicant', 'created_at', 'updated_at', 'submitted_at',
            'reviewed_at', 'reviewed_by'
        ]


class AdmissionApplicationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating admission applications."""
    
    class Meta:
        model = AdmissionApplication
        fields = [
            'full_name', 'email', 'phone', 'date_of_birth', 'address',
            'program', 'intake_semester', 'intake_year', 'previous_school',
            'previous_gpa', 'previous_certificates'
        ]
    
    def create(self, validated_data):
        validated_data['applicant'] = self.context['request'].user
        validated_data['status'] = 'draft'
        return super().create(validated_data)


class AdmissionApplicationSubmitSerializer(serializers.Serializer):
    """Serializer for submitting an application."""
    confirm = serializers.BooleanField(required=True)
    
    def validate_confirm(self, value):
        if not value:
            raise serializers.ValidationError("You must confirm submission")
        return value


class AdmissionReviewSerializer(serializers.Serializer):
    """Serializer for reviewing an application."""
    decision = serializers.ChoiceField(choices=[('accept', 'Accept'), ('reject', 'Reject')])
    notes = serializers.CharField(required=False, allow_blank=True)
    interview_date = serializers.DateTimeField(required=False, allow_null=True)


class ProgramIntakeSerializer(serializers.ModelSerializer):
    """Serializer for program intakes."""
    program_display = serializers.CharField(source='get_program_display', read_only=True)
    applications_count = serializers.IntegerField(read_only=True)
    available_slots = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = ProgramIntake
        fields = [
            'id', 'program', 'program_display', 'semester', 'year', 'capacity',
            'applications_count', 'available_slots', 'applications_open',
            'applications_close', 'start_date', 'is_active'
        ]
        read_only_fields = ['id']
