"""
Payment Gateway Integration - Stripe & PayPal
Handles online payments for tuition, fees, and other charges.
"""
import stripe
from django.conf import settings
from django.db import transaction
from decimal import Decimal

from .models import Payment, Invoice, StudentFee


def initialize_stripe():
    """Initialize Stripe with API key."""
    stripe.api_key = getattr(settings, 'STRIPE_SECRET_KEY', '')
    return stripe


class StripePaymentService:
    """Service for handling Stripe payments."""
    
    def __init__(self):
        self.stripe = initialize_stripe()
    
    def create_payment_intent(self, amount, currency='usd', metadata=None):
        """
        Create a Stripe PaymentIntent.
        
        Args:
            amount: Amount in smallest currency unit (cents for USD)
            currency: Currency code (default: usd)
            metadata: Dict with payment metadata
        
        Returns:
            PaymentIntent object
        """
        try:
            intent = self.stripe.PaymentIntent.create(
                amount=int(amount * 100),  # Convert to cents
                currency=currency.lower(),
                metadata=metadata or {},
                automatic_payment_methods={'enabled': True},
            )
            return {
                'success': True,
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id,
                'status': intent.status
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__
            }
    
    def confirm_payment(self, payment_intent_id):
        """Confirm a payment intent and get status."""
        try:
            intent = self.stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                'success': True,
                'status': intent.status,
                'amount': intent.amount / 100,  # Convert from cents
                'currency': intent.currency,
                'metadata': intent.metadata
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_customer(self, email, name, metadata=None):
        """Create a Stripe customer."""
        try:
            customer = self.stripe.Customer.create(
                email=email,
                name=name,
                metadata=metadata or {}
            )
            return {
                'success': True,
                'customer_id': customer.id
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_refund(self, payment_intent_id, amount=None):
        """Create a refund for a payment."""
        try:
            params = {'payment_intent': payment_intent_id}
            if amount:
                params['amount'] = int(amount * 100)  # Convert to cents
            
            refund = self.stripe.Refund.create(**params)
            return {
                'success': True,
                'refund_id': refund.id,
                'status': refund.status,
                'amount': refund.amount / 100
            }
        except stripe.error.StripeError as e:
            return {
                'success': False,
                'error': str(e)
            }


class PaymentGateway:
    """Main payment gateway interface."""
    
    def __init__(self):
        self.stripe = StripePaymentService()
    
    def process_tuition_payment(self, student, amount, payment_method='stripe', 
                                 academic_year=None, semester=None, metadata=None):
        """
        Process a tuition payment.
        
        Args:
            student: StudentProfile instance
            amount: Payment amount
            payment_method: 'stripe' or 'paypal'
            academic_year: Academic year for the payment
            semester: Semester for the payment
            metadata: Additional payment metadata
        
        Returns:
            Dict with payment status and details
        """
        # Prepare metadata
        payment_metadata = {
            'student_id': student.student_id,
            'student_name': student.user.get_full_name(),
            'student_email': student.user.email,
            'payment_type': 'tuition',
            'academic_year': academic_year or '',
            'semester': semester or '',
        }
        if metadata:
            payment_metadata.update(metadata)
        
        if payment_method == 'stripe':
            # Create Stripe PaymentIntent
            result = self.stripe.create_payment_intent(
                amount=amount,
                metadata=payment_metadata
            )
            
            if result['success']:
                # Create pending payment record
                with transaction.atomic():
                    payment = Payment.objects.create(
                        student=student,
                        amount=amount,
                        payment_method='online_card',
                        transaction_id=result['payment_intent_id'],
                        status='pending',
                        gateway='stripe',
                        gateway_payment_intent=result['payment_intent_id'],
                        metadata=payment_metadata
                    )
                    result['payment_id'] = payment.id
            
            return result
        
        elif payment_method == 'paypal':
            # PayPal integration would go here
            return {
                'success': False,
                'error': 'PayPal integration not yet implemented'
            }
        
        else:
            return {
                'success': False,
                'error': f'Unsupported payment method: {payment_method}'
            }
    
    def confirm_payment(self, payment_intent_id, gateway='stripe'):
        """Confirm a payment and update records."""
        if gateway == 'stripe':
            result = self.stripe.confirm_payment(payment_intent_id)
            
            if result['success'] and result['status'] == 'succeeded':
                # Update payment record
                try:
                    payment = Payment.objects.get(
                        gateway_payment_intent=payment_intent_id
                    )
                    payment.status = 'completed'
                    payment.paid_at = timezone.now()
                    payment.save()
                    
                    # Update student fee balance
                    self._update_fee_balance(payment)
                    
                    result['payment_record_id'] = payment.id
                except Payment.DoesNotExist:
                    result['warning'] = 'Payment record not found'
            
            return result
        
        return {'success': False, 'error': 'Unsupported gateway'}
    
    def _update_fee_balance(self, payment):
        """Update student fee balance after payment."""
        try:
            student_fee = StudentFee.objects.get(student=payment.student)
            student_fee.amount_paid += payment.amount
            student_fee.calculate_balance()
            student_fee.save()
        except StudentFee.DoesNotExist:
            pass
    
    def get_payment_history(self, student):
        """Get payment history for a student."""
        payments = Payment.objects.filter(
            student=student
        ).order_by('-created_at')
        
        return [
            {
                'id': p.id,
                'amount': float(p.amount),
                'status': p.status,
                'payment_method': p.payment_method,
                'transaction_id': p.transaction_id,
                'gateway': p.gateway,
                'paid_at': p.paid_at.isoformat() if p.paid_at else None,
                'created_at': p.created_at.isoformat()
            }
            for p in payments
        ]


# Webhook handler for Stripe
def handle_stripe_webhook(payload, signature):
    """
    Handle Stripe webhook events.
    
    Args:
        payload: Raw request body
        signature: Stripe signature header
    
    Returns:
        Dict with handling result
    """
    stripe = initialize_stripe()
    webhook_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', '')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, signature, webhook_secret
        )
    except ValueError:
        return {'success': False, 'error': 'Invalid payload'}
    except stripe.error.SignatureVerificationError:
        return {'success': False, 'error': 'Invalid signature'}
    
    # Handle events
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        
        # Update payment record
        try:
            payment = Payment.objects.get(
                gateway_payment_intent=payment_intent['id']
            )
            payment.status = 'completed'
            payment.paid_at = timezone.now()
            payment.gateway_response = event
            payment.save()
            
            # Update fee balance
            gateway = PaymentGateway()
            gateway._update_fee_balance(payment)
            
            return {
                'success': True,
                'event': 'payment_intent.succeeded',
                'payment_id': payment.id
            }
        except Payment.DoesNotExist:
            return {
                'success': False,
                'error': 'Payment record not found'
            }
    
    elif event['type'] == 'payment_intent.payment_failed':
        payment_intent = event['data']['object']
        
        try:
            payment = Payment.objects.get(
                gateway_payment_intent=payment_intent['id']
            )
            payment.status = 'failed'
            payment.gateway_response = event
            payment.save()
            
            return {
                'success': True,
                'event': 'payment_intent.payment_failed',
                'payment_id': payment.id
            }
        except Payment.DoesNotExist:
            return {'success': False, 'error': 'Payment record not found'}
    
    return {'success': True, 'event': event['type'], 'message': 'Event not handled'}
