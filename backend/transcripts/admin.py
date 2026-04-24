from django.contrib import admin
from .models import Transcript, Certificate, TranscriptRequest
from .models_enhanced import DocumentAuditLog, VerificationAttempt, DocumentTemplate, PKICertificate


@admin.register(Transcript)
class TranscriptAdmin(admin.ModelAdmin):
    list_display = [
        'transcript_number', 'student', 'academic_year', 'semester', 
        'cgpa', 'status', 'signature_valid', 'is_revoked', 'generated_at'
    ]
    list_filter = ['status', 'academic_year', 'semester', 'signature_valid', 'is_revoked']
    search_fields = ['transcript_number', 'student__student_id', 'document_uuid']
    readonly_fields = [
        'generated_at', 'verified_at', 'document_uuid', 'document_hash',
        'signature_timestamp', 'verification_count', 'last_verified_at',
        'revoked_at', 'get_verification_url', 'get_security_summary'
    ]
    fieldsets = (
        ('Document Information', {
            'fields': (
                'student', 'transcript_number', 'academic_year', 
                'semester', 'cgpa', 'total_credits', 'status'
            )
        }),
        ('Security Features', {
            'fields': (
                'document_uuid', 'document_hash', 'qr_code_data', 
                'signature_valid', 'signature_timestamp', 'security_features'
            ),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': (
                'verification_count', 'last_verified_at', 
                'get_verification_url', 'get_security_summary'
            ),
            'classes': ('collapse',)
        }),
        ('Revocation', {
            'fields': ('is_revoked', 'revoked_at', 'revoked_reason', 'revoked_by'),
            'classes': ('collapse',)
        }),
        ('Files', {
            'fields': ('pdf_file', 'qr_code_image')
        }),
        ('Metadata', {
            'fields': ('generated_at', 'generated_by', 'verified_at', 'verified_by', 'notes'),
            'classes': ('collapse',)
        }),
    )
    
    def get_verification_url(self, obj):
        return obj.get_verification_url()
    get_verification_url.short_description = 'Verification URL'
    
    def get_security_summary(self, obj):
        import json
        return json.dumps(obj.get_security_summary(), indent=2)
    get_security_summary.short_description = 'Security Summary'


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = [
        'certificate_number', 'student', 'certificate_type', 'title', 
        'status', 'signature_valid', 'is_revoked', 'issue_date'
    ]
    list_filter = ['certificate_type', 'status', 'signature_valid', 'is_revoked']
    search_fields = ['certificate_number', 'student__student_id', 'title', 'document_uuid']
    readonly_fields = [
        'generated_at', 'verified_at', 'document_uuid', 'document_hash',
        'signature_timestamp', 'verification_count', 'last_verified_at',
        'revoked_at', 'get_verification_url', 'get_security_summary'
    ]
    fieldsets = (
        ('Certificate Information', {
            'fields': (
                'student', 'certificate_type', 'certificate_number', 
                'title', 'description', 'issue_date', 'expiry_date', 'status'
            )
        }),
        ('Security Features', {
            'fields': (
                'document_uuid', 'document_hash', 'qr_code_data', 
                'signature_valid', 'signature_timestamp', 'security_features'
            ),
            'classes': ('collapse',)
        }),
        ('Verification', {
            'fields': (
                'verification_count', 'last_verified_at',
                'get_verification_url', 'get_security_summary'
            ),
            'classes': ('collapse',)
        }),
        ('Revocation', {
            'fields': ('is_revoked', 'revoked_at', 'revoked_reason', 'revoked_by'),
            'classes': ('collapse',)
        }),
        ('Files', {
            'fields': ('pdf_file', 'qr_code_image')
        }),
        ('Metadata', {
            'fields': ('generated_at', 'generated_by', 'verified_at', 'verified_by'),
            'classes': ('collapse',)
        }),
    )
    
    def get_verification_url(self, obj):
        return obj.get_verification_url()
    get_verification_url.short_description = 'Verification URL'
    
    def get_security_summary(self, obj):
        import json
        return json.dumps(obj.get_security_summary(), indent=2)
    get_security_summary.short_description = 'Security Summary'


@admin.register(TranscriptRequest)
class TranscriptRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'purpose', 'status', 'fee_paid', 'requested_at']
    list_filter = ['status', 'fee_paid']
    search_fields = ['student__student_id']
    readonly_fields = ['requested_at', 'processed_at']


@admin.register(DocumentAuditLog)
class DocumentAuditLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'document_type', 'document_uuid', 'performed_by', 'timestamp']
    list_filter = ['action', 'document_type', 'timestamp']
    search_fields = ['document_uuid', 'performed_by__username']
    readonly_fields = ['timestamp', 'details_pretty']
    date_hierarchy = 'timestamp'
    
    def details_pretty(self, obj):
        import json
        return json.dumps(obj.details, indent=2)
    details_pretty.short_description = 'Details'


@admin.register(VerificationAttempt)
class VerificationAttemptAdmin(admin.ModelAdmin):
    list_display = ['result', 'document_uuid', 'verification_method', 'ip_address', 'timestamp']
    list_filter = ['result', 'verification_method', 'timestamp']
    search_fields = ['document_uuid', 'ip_address']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'


@admin.register(DocumentTemplate)
class DocumentTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'template_type', 'is_active', 'is_default', 'created_at']
    list_filter = ['template_type', 'is_active', 'is_default']
    search_fields = ['name']


@admin.register(PKICertificate)
class PKICertificateAdmin(admin.ModelAdmin):
    list_display = ['name', 'cert_type', 'is_active', 'is_default', 'days_until_expiry', 'created_at']
    list_filter = ['cert_type', 'is_active']
    readonly_fields = ['serial_number', 'issuer', 'subject', 'days_until_expiry', 'is_expired']
    
    def days_until_expiry(self, obj):
        return obj.days_until_expiry
    days_until_expiry.short_description = 'Days Until Expiry'
