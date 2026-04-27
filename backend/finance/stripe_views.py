"""
Stripe API Views
"""
from rest_framework import views, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.conf import settings
from django.utils import timezone

from .payment_gateway import PaymentGateway, handle_stripe_webhook
from core.models import StudentProfile


class CreatePaymentIntentView(views.APIView):
    """Create a Stripe PaymentIntent for tuition payment."""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        student_id = request.data.get('student_id')
        amount = request.data.get('amount')
        academic_year = request.data.get('academic_year')
        semester = request.data.get('semester')
        
        # If student_id not provided, use current user's student profile
        if not student_id and hasattr(request.user, 'student_profile'):
            student = request.user.student_profile
        else:
            try:
                student = StudentProfile.objects.get(student_id=student_id)
            except StudentProfile.DoesNotExist:
                return Response(
                    {'error': 'Student not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        if not amount:
            return Response(
                {'error': 'Amount is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        gateway = PaymentGateway()
        result = gateway.process_tuition_payment(
            student=student,
            amount=float(amount),
            academic_year=academic_year,
            semester=semester
        )
        
        if result['success']:
            return Response({
                'client_secret': result['client_secret'],
                'payment_intent_id': result['payment_intent_id'],
                'payment_id': result.get('payment_id')
            })
        else:
            return Response(
                {'error': result.get('error', 'Payment creation failed')},
                status=status.HTTP_400_BAD_REQUEST
            )


class ConfirmPaymentView(views.APIView):
    """Confirm a payment after Stripe processing."""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        payment_intent_id = request.data.get('payment_intent_id')
        
        if not payment_intent_id:
            return Response(
                {'error': 'payment_intent_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        gateway = PaymentGateway()
        result = gateway.confirm_payment(payment_intent_id)
        
        if result['success']:
            return Response({
                'status': result['status'],
                'amount': result['amount'],
                'payment_record_id': result.get('payment_record_id')
            })
        else:
            return Response(
                {'error': result.get('error', 'Confirmation failed')},
                status=status.HTTP_400_BAD_REQUEST
            )


class PaymentHistoryView(views.APIView):
    """Get payment history for a student."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Get student profile
        if hasattr(request.user, 'student_profile'):
            student = request.user.student_profile
        elif request.user.is_staff and request.query_params.get('student_id'):
            try:
                student = StudentProfile.objects.get(
                    student_id=request.query_params.get('student_id')
                )
            except StudentProfile.DoesNotExist:
                return Response(
                    {'error': 'Student not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            return Response(
                {'error': 'Student profile not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        gateway = PaymentGateway()
        history = gateway.get_payment_history(student)
        
        return Response({
            'student_id': student.student_id,
            'payments': history
        })


@api_view(['POST'])
def stripe_webhook(request):
    """
    Stripe webhook endpoint.
    Must be publicly accessible (no authentication).
    """
    payload = request.body
    sig_header = request.headers.get('Stripe-Signature')
    
    result = handle_stripe_webhook(payload, sig_header)
    
    if result['success']:
        return Response({'status': 'ok'})
    else:
        return Response(
            {'error': result.get('error', 'Webhook handling failed')},
            status=status.HTTP_400_BAD_REQUEST
        )


class StripeConfigView(views.APIView):
    """Get Stripe public key for frontend."""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        publishable_key = getattr(settings, 'STRIPE_PUBLISHABLE_KEY', '')
        
        return Response({
            'publishable_key': publishable_key,
            'currency': 'usd',
            'currency_symbol': '$'
        })
