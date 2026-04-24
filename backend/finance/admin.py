from django.contrib import admin
from .models import FeeStructure, StudentFee, Payment, Invoice


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ['program', 'semester', 'academic_year', 'total_fee', 'is_active']
    list_filter = ['is_active', 'semester', 'academic_year']
    search_fields = ['program']
    readonly_fields = ['total_fee']


@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):
    list_display = ['student', 'fee_structure', 'amount_due', 'amount_paid', 'status', 'due_date']
    list_filter = ['status', 'due_date']
    search_fields = ['student__student_id', 'student__user__username']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'student_fee', 'amount', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_method']
    search_fields = ['transaction_id', 'reference_number']
    readonly_fields = ['created_at']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'student', 'total_amount', 'final_amount', 'status', 'issue_date']
    list_filter = ['status', 'issue_date']
    search_fields = ['invoice_number', 'student__student_id']
    filter_horizontal = ['fees']
