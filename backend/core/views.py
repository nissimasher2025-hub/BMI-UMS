from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .models import StudentProfile, FacultyProfile
from .serializers import (
    CustomTokenObtainPairSerializer,
    CustomUserSerializer,
    CustomUserCreateSerializer,
    StudentProfileSerializer,
    FacultyProfileSerializer,
    PasswordChangeSerializer,
    UserRegistrationSerializer,
)

CustomUser = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT login endpoint with user info."""
    serializer_class = CustomTokenObtainPairSerializer


class UserRegistrationView(generics.CreateAPIView):
    """Endpoint for public user registration."""
    queryset = CustomUser.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]


class UserListView(generics.ListCreateAPIView):
    """List and create users (Admin only)."""
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return CustomUserCreateSerializer
        return CustomUserSerializer


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a user."""
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        # Allow users to access their own profile
        pk = self.kwargs.get('pk')
        if pk == 'me':
            return self.request.user
        return super().get_object()


class CurrentUserView(APIView):
    """Get current authenticated user info."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        serializer = CustomUserSerializer(request.user)
        return Response(serializer.data)


class PasswordChangeView(APIView):
    """Change user password."""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            
            # Check old password
            if not user.check_password(serializer.validated_data['old_password']):
                return Response(
                    {'error': 'Old password is incorrect'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Set new password
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return Response(
                {'message': 'Password changed successfully'},
                status=status.HTTP_200_OK
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StudentProfileListView(generics.ListCreateAPIView):
    """List and create student profiles."""
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students can only see their own profile
        if user.is_student:
            return StudentProfile.objects.filter(user=user)
        
        # Faculty can see students in their department
        if user.is_faculty and hasattr(user, 'faculty_profile'):
            return StudentProfile.objects.filter(
                department=user.faculty_profile.department
            )
        
        # Admin and other staff can see all
        return StudentProfile.objects.all()


class StudentProfileDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve or update a student profile."""
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'student_id'


class FacultyProfileListView(generics.ListCreateAPIView):
    """List and create faculty profiles."""
    queryset = FacultyProfile.objects.all()
    serializer_class = FacultyProfileSerializer
    permission_classes = [permissions.IsAuthenticated]


class FacultyProfileDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve or update a faculty profile."""
    queryset = FacultyProfile.objects.all()
    serializer_class = FacultyProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'employee_id'
