from rest_framework import generics, permissions, status, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import AdmissionApplication, AdmissionDocument, ProgramIntake
from .serializers import (
    AdmissionApplicationSerializer,
    AdmissionApplicationCreateSerializer,
    AdmissionApplicationSubmitSerializer,
    AdmissionReviewSerializer,
    AdmissionDocumentSerializer,
    ProgramIntakeSerializer,
)


class AdmissionApplicationViewSet(ModelViewSet):
    """ViewSet for managing admission applications."""
    queryset = AdmissionApplication.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'program', 'intake_semester', 'intake_year']
    search_fields = ['full_name', 'email', 'previous_school']
    ordering_fields = ['created_at', 'updated_at', 'status']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return AdmissionApplicationCreateSerializer
        elif self.action == 'submit':
            return AdmissionApplicationSubmitSerializer
        elif self.action == 'review':
            return AdmissionReviewSerializer
        return AdmissionApplicationSerializer
    
    def get_queryset(self):
        user = self.request.user
        
        # Students can only see their own applications
        if user.is_student:
            return AdmissionApplication.objects.filter(applicant=user)
        
        # Admin and staff can see all
        return AdmissionApplication.objects.all()
    
    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit application for review."""
        application = self.get_object()
        
        # Check if user owns this application
        if application.applicant != request.user:
            return Response(
                {'error': 'You can only submit your own applications'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        application.submit()
        
        return Response(
            {'message': 'Application submitted successfully', 'status': application.status},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def review(self, request, pk=None):
        """Review and accept/reject application (Admin only)."""
        application = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        decision = serializer.validated_data['decision']
        notes = serializer.validated_data.get('notes', '')
        interview_date = serializer.validated_data.get('interview_date')
        
        if interview_date:
            application.interview_date = interview_date
        
        if decision == 'accept':
            application.accept(request.user, notes)
            message = 'Application accepted successfully'
        else:
            application.reject(request.user, notes)
            message = 'Application rejected'
        
        return Response(
            {'message': message, 'status': application.status},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'])
    def upload_document(self, request, pk=None):
        """Upload document to application."""
        application = self.get_object()
        
        # Check if user owns this application
        if application.applicant != request.user:
            return Response(
                {'error': 'You can only upload documents to your own applications'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = AdmissionDocumentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(application=application)
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ProgramIntakeViewSet(ModelViewSet):
    """ViewSet for managing program intakes."""
    queryset = ProgramIntake.objects.all()
    serializer_class = ProgramIntakeSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['program', 'semester', 'year', 'is_active']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Only show intakes that are currently open for applications."""
        queryset = ProgramIntake.objects.all()
        
        # For regular users, only show open intakes
        if not self.request.user.is_staff:
            now = timezone.now()
            queryset = queryset.filter(
                is_active=True,
                applications_open__lte=now,
                applications_close__gte=now
            )
        
        return queryset
