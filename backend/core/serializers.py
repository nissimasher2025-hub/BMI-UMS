from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import CustomUser, StudentProfile, FacultyProfile


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with user info."""
    
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
            'role': self.user.role,
            'full_name': self.user.get_full_name(),
        }
        return data


class CustomUserSerializer(serializers.ModelSerializer):
    """Serializer for CustomUser model."""
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'role', 'role_display', 'phone', 'address',
            'date_of_birth', 'profile_picture', 'date_joined', 'is_active'
        ]
        read_only_fields = ['id', 'date_joined']


class CustomUserCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new users."""
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = CustomUser
        fields = [
            'username', 'email', 'password', 'first_name', 'last_name',
            'role', 'phone', 'date_of_birth'
        ]
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.save()
        return user


class StudentProfileSerializer(serializers.ModelSerializer):
    """Serializer for StudentProfile model."""
    user = CustomUserSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = StudentProfile
        fields = [
            'id', 'user', 'student_id', 'program', 'department',
            'enrollment_date', 'expected_graduation', 'status',
            'status_display', 'gpa'
        ]
        read_only_fields = ['id', 'enrollment_date']


class StudentProfileCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating student profiles."""
    
    class Meta:
        model = StudentProfile
        fields = [
            'student_id', 'program', 'department', 'expected_graduation'
        ]


class FacultyProfileSerializer(serializers.ModelSerializer):
    """Serializer for FacultyProfile model."""
    user = CustomUserSerializer(read_only=True)
    designation_display = serializers.CharField(source='get_designation_display', read_only=True)
    
    class Meta:
        model = FacultyProfile
        fields = [
            'id', 'user', 'employee_id', 'department', 'designation',
            'designation_display', 'joining_date', 'specialization',
            'qualifications', 'office_location'
        ]
        read_only_fields = ['id', 'joining_date']


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change."""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    confirm_password = serializers.CharField(required=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError("New passwords don't match")
        return attrs


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for public user registration (applicants)."""
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = CustomUser
        fields = [
            'username', 'email', 'password', 'first_name', 'last_name',
            'phone', 'date_of_birth'
        ]
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = CustomUser(**validated_data)
        user.set_password(password)
        user.role = 'student'  # Default role for registrations
        user.save()
        return user
