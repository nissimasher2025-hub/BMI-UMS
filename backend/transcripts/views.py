from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.core.files.base import ContentFile
from weasyprint import HTML
import tempfile
import io

from .models import Transcript, Certificate, TranscriptRequest
from .models_enhanced import DocumentAuditLog
from .serializers import (
    TranscriptSerializer,
    TranscriptGenerateSerializer,
    CertificateSerializer,
    TranscriptRequestSerializer,
    TranscriptRequestCreateSerializer,
    CertificateGenerateSerializer,
)
from .security_services import DocumentGenerationService


class TranscriptViewSet(ModelViewSet):
    """ViewSet for managing transcripts."""
    queryset = Transcript.objects.all()
    serializer_class = TranscriptSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'academic_year', 'semester']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'generate']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students can only see their own transcripts
        if user.is_student and hasattr(user, 'student_profile'):
            return Transcript.objects.filter(student=user.student_profile)
        
        # Admin can see all
        return Transcript.objects.all()
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def generate(self, request):
        """Generate a new transcript PDF."""
        serializer = TranscriptGenerateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        from core.models import StudentProfile
        from students.models import CourseEnrollment
        
        student = StudentProfile.objects.get(student_id=serializer.validated_data['student_id'])
        
        # Get all course enrollments for the student
        enrollments = CourseEnrollment.objects.filter(
            student=student
        ).select_related('course').order_by('-year', '-semester')
        
        # Calculate CGPA
        if enrollments.exists():
            total_points = 0
            total_credits = 0
            for enrollment in enrollments:
                if enrollment.grade_points and enrollment.course.credits:
                    total_points += float(enrollment.grade_points) * enrollment.course.credits
                    total_credits += enrollment.course.credits
            
            cgpa = round(total_points / total_credits, 2) if total_credits > 0 else None
        else:
            cgpa = None
            total_credits = 0
        
        # Generate transcript number
        from datetime import datetime
        transcript_number = f"BMI-TR-{datetime.now().strftime('%Y%m%d')}-{student.student_id}"
        
        # Create transcript record
        transcript = Transcript.objects.create(
            student=student,
            transcript_number=transcript_number,
            academic_year=serializer.validated_data['academic_year'],
            semester=serializer.validated_data.get('semester', ''),
            cgpa=cgpa,
            total_credits=total_credits,
            status='generated',
            generated_by=request.user
        )
        
        # Generate secure PDF with DocumentGenerationService
        doc_service = DocumentGenerationService()
        pdf_bytes = doc_service.generate_transcript_pdf(transcript, enrollments)
        
        # Save PDF
        transcript.pdf_file.save(
            f'{transcript_number}.pdf',
            ContentFile(pdf_bytes)
        )
        
        # Log generation
        DocumentAuditLog.objects.create(
            document_type='transcript',
            document_id=transcript.id,
            document_uuid=transcript.document_uuid,
            action='generated',
            performed_by=request.user,
            details={
                'transcript_number': transcript_number,
                'academic_year': transcript.academic_year,
                'security_features': transcript.security_features
            }
        )
        
        return Response(
            TranscriptSerializer(transcript).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download transcript PDF."""
        transcript = self.get_object()
        
        # Check permissions
        if request.user.is_student and transcript.student.user != request.user:
            return Response(
                {'error': 'You can only download your own transcripts'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not transcript.pdf_file:
            return Response(
                {'error': 'PDF not generated yet'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Log download
        DocumentAuditLog.objects.create(
            document_type='transcript',
            document_id=transcript.id,
            document_uuid=transcript.document_uuid,
            action='downloaded',
            performed_by=request.user if request.user.is_authenticated else None,
            details={'transcript_number': transcript.transcript_number}
        )
        
        response = HttpResponse(transcript.pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{transcript.transcript_number}.pdf"'
        return response
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def verify(self, request, pk=None):
        """Verify a transcript."""
        transcript = self.get_object()
        transcript.status = 'verified'
        transcript.verified_at = timezone.now()
        transcript.verified_by = request.user
        transcript.save()
        
        return Response(
            {'message': 'Transcript verified successfully', 'status': transcript.status},
            status=status.HTTP_200_OK
        )


class CertificateViewSet(ModelViewSet):
    """ViewSet for managing certificates."""
    queryset = Certificate.objects.all()
    serializer_class = CertificateSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['certificate_type', 'status', 'issue_date']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_student and hasattr(user, 'student_profile'):
            return Certificate.objects.filter(student=user.student_profile)
        
        return Certificate.objects.all()
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """Download certificate PDF."""
        certificate = self.get_object()
        
        if request.user.is_student and certificate.student.user != request.user:
            return Response(
                {'error': 'You can only download your own certificates'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not certificate.pdf_file:
            return Response(
                {'error': 'PDF not generated yet'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Log download
        DocumentAuditLog.objects.create(
            document_type='certificate',
            document_id=certificate.id,
            document_uuid=certificate.document_uuid,
            action='downloaded',
            performed_by=request.user if request.user.is_authenticated else None,
            details={'certificate_number': certificate.certificate_number}
        )
        
        response = HttpResponse(certificate.pdf_file, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{certificate.certificate_number}.pdf"'
        return response
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def generate(self, request):
        """Generate a new certificate with security features."""
        serializer = CertificateGenerateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        from core.models import StudentProfile
        
        student = StudentProfile.objects.get(
            student_id=serializer.validated_data['student_id']
        )
        
        # Generate certificate number
        from datetime import datetime
        cert_number = f"BMI-CERT-{datetime.now().strftime('%Y%m%d')}-{student.student_id}"
        
        # Create certificate record
        certificate = Certificate.objects.create(
            student=student,
            certificate_type=serializer.validated_data['certificate_type'],
            certificate_number=cert_number,
            title=serializer.validated_data['title'],
            description=serializer.validated_data.get('description', ''),
            issue_date=serializer.validated_data['issue_date'],
            expiry_date=serializer.validated_data.get('expiry_date'),
            status='generated',
            generated_by=request.user
        )
        
        # Generate secure PDF
        doc_service = DocumentGenerationService()
        pdf_bytes = doc_service.generate_certificate_pdf(certificate)
        
        # Save PDF
        certificate.pdf_file.save(
            f'{cert_number}.pdf',
            ContentFile(pdf_bytes)
        )
        
        # Log creation
        DocumentAuditLog.objects.create(
            document_type='certificate',
            document_id=certificate.id,
            document_uuid=certificate.document_uuid,
            action='generated',
            performed_by=request.user,
            details={
                'certificate_number': cert_number,
                'certificate_type': certificate.certificate_type,
                'security_features': certificate.security_features
            }
        )
        
        return Response(
            CertificateSerializer(certificate).data,
            status=status.HTTP_201_CREATED
        )


class TranscriptRequestViewSet(ModelViewSet):
    """ViewSet for managing transcript requests."""
    queryset = TranscriptRequest.objects.all()
    serializer_class = TranscriptRequestSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'fee_paid']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TranscriptRequestCreateSerializer
        return TranscriptRequestSerializer
    
    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'process']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.is_student and hasattr(user, 'student_profile'):
            return TranscriptRequest.objects.filter(student=user.student_profile)
        
        return TranscriptRequest.objects.all()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def process(self, request, pk=None):
        """Process a transcript request."""
        transcript_request = self.get_object()
        
        if transcript_request.status == 'completed':
            return Response(
                {'error': 'Request already completed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not transcript_request.fee_paid:
            return Response(
                {'error': 'Fee must be paid before processing'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        transcript_request.status = 'processing'
        transcript_request.processed_by = request.user
        transcript_request.save()
        
        # TODO: Trigger transcript generation
        # TODO: Send notification to student
        
        return Response(
            {'message': 'Request is being processed', 'status': transcript_request.status},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def mark_paid(self, request, pk=None):
        """Mark request fee as paid."""
        transcript_request = self.get_object()
        transcript_request.fee_paid = True
        transcript_request.save()
        
        return Response(
            {'message': 'Fee marked as paid'},
            status=status.HTTP_200_OK
        )


class StudentTranscriptsListView(APIView):
    """Get all transcripts for a student."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if not user.is_student:
            return Response(
                {'error': 'Only students can access their transcripts'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not hasattr(user, 'student_profile'):
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        transcripts = Transcript.objects.filter(
            student=user.student_profile
        ).order_by('-generated_at')
        
        return Response({
            'count': transcripts.count(),
            'transcripts': TranscriptSerializer(transcripts, many=True).data
        })
