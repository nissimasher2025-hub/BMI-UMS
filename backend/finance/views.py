from rest_framework import generics, permissions, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import FeeStructure, StudentFee, Payment, Invoice
from .serializers import (
    FeeStructureSerializer,
    StudentFeeSerializer,
    StudentFeeCreateSerializer,
    PaymentSerializer,
    PaymentCreateSerializer,
    InvoiceSerializer,
    InvoiceCreateSerializer,
)


class FeeStructureViewSet(ModelViewSet):
    """ViewSet for managing fee structures."""
    queryset = FeeStructure.objects.filter(is_active=True)
    serializer_class = FeeStructureSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['program', 'semester', 'academic_year', 'is_active']
    search_fields = ['program', 'description']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class StudentFeeViewSet(ModelViewSet):
    """ViewSet for managing student fees."""
    queryset = StudentFee.objects.all()
    serializer_class = StudentFeeSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'due_date']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return StudentFeeCreateSerializer
        return StudentFeeSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students can only see their own fees
        if user.is_student and hasattr(user, 'student_profile'):
            return StudentFee.objects.filter(student=user.student_profile)
        
        # Finance staff and admin can see all
        if user.is_finance or user.is_admin:
            return StudentFee.objects.all()
        
        return StudentFee.objects.none()
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context


class PaymentViewSet(ModelViewSet):
    """ViewSet for managing payments."""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'payment_method']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PaymentCreateSerializer
        return PaymentSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students can only see their own payments
        if user.is_student and hasattr(user, 'student_profile'):
            return Payment.objects.filter(student_fee__student=user.student_profile)
        
        # Finance staff and admin can see all
        if user.is_finance or user.is_admin:
            return Payment.objects.all()
        
        return Payment.objects.none()
    
    def perform_create(self, serializer):
        payment = serializer.save(processed_by=self.request.user)
        
        # Update student fee if payment is completed
        if payment.status == 'completed':
            payment.student_fee.amount_paid += payment.amount
            payment.student_fee.update_status()


class InvoiceViewSet(ModelViewSet):
    """ViewSet for managing invoices."""
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'issue_date', 'due_date']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return InvoiceCreateSerializer
        return InvoiceSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Students can only see their own invoices
        if user.is_student and hasattr(user, 'student_profile'):
            return Invoice.objects.filter(student=user.student_profile)
        
        # Finance staff and admin can see all
        if user.is_finance or user.is_admin:
            return Invoice.objects.all()
        
        return Invoice.objects.none()


class StudentFeeSummaryView(APIView):
    """Get fee summary for a student."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        if not user.is_student:
            return Response(
                {'error': 'Only students can access fee summary'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if not hasattr(user, 'student_profile'):
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        fees = StudentFee.objects.filter(student=user.student_profile)
        
        summary = {
            'total_due': sum(f.amount_due for f in fees),
            'total_paid': sum(f.amount_paid for f in fees),
            'total_balance': sum(f.balance for f in fees),
            'pending_count': fees.filter(status='pending').count(),
            'overdue_count': fees.filter(status='overdue').count(),
            'recent_fees': StudentFeeSerializer(fees.order_by('-created_at')[:5], many=True).data,
        }
        
        return Response(summary)
