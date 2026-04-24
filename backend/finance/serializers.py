from rest_framework import serializers
from .models import FeeStructure, StudentFee, Payment, Invoice


class FeeStructureSerializer(serializers.ModelSerializer):
    """Serializer for fee structures."""
    total_fee = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = FeeStructure
        fields = [
            'id', 'program', 'semester', 'academic_year', 'tuition_fee',
            'registration_fee', 'examination_fee', 'library_fee',
            'laboratory_fee', 'other_fees', 'total_fee', 'description', 'is_active'
        ]
        read_only_fields = ['id']


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer for payments."""
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    processed_by_name = serializers.CharField(source='processed_by.get_full_name', read_only=True)
    
    class Meta:
        model = Payment
        fields = [
            'id', 'amount', 'payment_method', 'payment_method_display',
            'transaction_id', 'reference_number', 'status', 'status_display',
            'paid_at', 'processed_by', 'processed_by_name', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'paid_at']


class PaymentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payments."""
    
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'transaction_id', 'reference_number', 'notes']


class StudentFeeSerializer(serializers.ModelSerializer):
    """Serializer for student fees."""
    fee_structure = FeeStructureSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    balance = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    payments = PaymentSerializer(many=True, read_only=True)
    
    class Meta:
        model = StudentFee
        fields = [
            'id', 'fee_structure', 'amount_due', 'amount_paid', 'discount',
            'balance', 'status', 'status_display', 'due_date', 'payments',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class StudentFeeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating student fees."""
    
    class Meta:
        model = StudentFee
        fields = ['student', 'fee_structure', 'amount_due', 'discount', 'due_date']


class InvoiceSerializer(serializers.ModelSerializer):
    """Serializer for invoices."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    fees = StudentFeeSerializer(many=True, read_only=True)
    final_amount = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'fees', 'total_amount', 'discount',
            'tax_amount', 'final_amount', 'status', 'status_display',
            'issue_date', 'due_date', 'notes', 'terms', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'final_amount']


class InvoiceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating invoices."""
    fee_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True
    )
    
    class Meta:
        model = Invoice
        fields = [
            'student', 'invoice_number', 'fee_ids', 'total_amount',
            'discount', 'tax_amount', 'due_date', 'notes', 'terms'
        ]
    
    def create(self, validated_data):
        fee_ids = validated_data.pop('fee_ids')
        invoice = Invoice.objects.create(**validated_data)
        
        # Add fees to invoice
        from .models import StudentFee
        fees = StudentFee.objects.filter(id__in=fee_ids)
        invoice.fees.set(fees)
        
        return invoice
