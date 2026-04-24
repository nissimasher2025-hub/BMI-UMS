import hashlib
import uuid
import json
from django.db import models
from django.conf import settings
from django.utils import timezone


class Transcript(models.Model):
    """Student academic transcripts with advanced security features."""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('generated', 'Generated'),
        ('verified', 'Verified'),
        ('issued', 'Issued'),
        ('revoked', 'Revoked'),
    ]
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='transcripts'
    )
    
    # Transcript details
    transcript_number = models.CharField(max_length=30, unique=True)
    academic_year = models.CharField(max_length=9)  # e.g., "2024-2025"
    semester = models.CharField(max_length=20, blank=True)
    
    # Content
    cgpa = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    total_credits = models.PositiveIntegerField(default=0)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # PDF File
    pdf_file = models.FileField(upload_to='transcripts/', blank=True)
    
    # Security Features
    document_uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
        help_text="Unique identifier for verification"
    )
    
    document_hash = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text="SHA-256 hash of document content"
    )
    
    document_hash_algorithm = models.CharField(
        max_length=10,
        default='sha256',
        help_text="Hash algorithm used for fingerprinting"
    )
    
    qr_code_data = models.TextField(
        blank=True,
        help_text="Embedded QR code verification data"
    )
    
    qr_code_image = models.ImageField(
        upload_to='documents/qr_codes/transcripts/',
        blank=True,
        help_text="Generated QR code image"
    )
    
    signature_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Digital signature metadata"
    )
    
    signature_timestamp = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the document was digitally signed"
    )
    
    signature_valid = models.BooleanField(
        default=False,
        help_text="Whether the digital signature is valid"
    )
    
    security_features = models.JSONField(
        default=dict,
        blank=True,
        help_text="Enabled security features for this document"
    )
    
    verification_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times this document has been verified"
    )
    
    last_verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last verification timestamp"
    )
    
    # Revocation
    is_revoked = models.BooleanField(
        default=False,
        help_text="Whether this document has been revoked"
    )
    
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the document was revoked"
    )
    
    revoked_reason = models.TextField(
        blank=True,
        help_text="Reason for revocation"
    )
    
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='revoked_transcripts',
        help_text="User who revoked this document"
    )
    
    # Metadata
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_transcripts'
    )
    
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_transcripts'
    )
    
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Transcript'
        verbose_name_plural = 'Transcripts'
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['document_uuid', 'status']),
            models.Index(fields=['document_hash']),
            models.Index(fields=['is_revoked', 'status']),
        ]
    
    def __str__(self):
        return f"Transcript {self.transcript_number} - {self.student.student_id}"
    
    def compute_hash(self, content_data):
        """Compute SHA-256 hash of document content."""
        canonical = json.dumps(content_data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    
    def verify_hash(self, content_data):
        """Verify that the provided content matches the stored hash."""
        if not self.document_hash:
            return False
        computed = self.compute_hash(content_data)
        return computed == self.document_hash
    
    def revoke(self, user, reason=""):
        """Revoke this document."""
        self.is_revoked = True
        self.revoked_at = timezone.now()
        self.revoked_by = user
        self.revoked_reason = reason
        self.save()
    
    def increment_verification(self):
        """Increment verification counter."""
        self.verification_count += 1
        self.last_verified_at = timezone.now()
        self.save(update_fields=['verification_count', 'last_verified_at'])
    
    def get_verification_url(self):
        """Get the public verification URL for this document."""
        from django.conf import settings
        base_url = getattr(settings, 'VERIFICATION_BASE_URL', '')
        return f"{base_url}/verify/{self.document_uuid}"
    
    def get_security_summary(self):
        """Get a summary of security features."""
        return {
            'document_uuid': str(self.document_uuid),
            'document_hash': self.document_hash[:16] + '...' if self.document_hash else None,
            'qr_code_enabled': bool(self.qr_code_data),
            'digitally_signed': bool(self.signature_data),
            'signature_valid': self.signature_valid,
            'is_revoked': self.is_revoked,
            'verification_count': self.verification_count,
            'security_features': self.security_features,
        }


class Certificate(models.Model):
    """Academic certificates (degree, completion, etc.)."""
    
    CERTIFICATE_TYPES = [
        ('degree', 'Degree Certificate'),
        ('completion', 'Course Completion'),
        ('achievement', 'Achievement Certificate'),
        ('transcript', 'Official Transcript'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('generated', 'Generated'),
        ('verified', 'Verified'),
        ('issued', 'Issued'),
    ]
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    
    certificate_type = models.CharField(max_length=20, choices=CERTIFICATE_TYPES)
    certificate_number = models.CharField(max_length=30, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    issue_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # PDF File
    pdf_file = models.FileField(upload_to='certificates/', blank=True)
    
    # Security Features (same as Transcript)
    document_uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
        help_text="Unique identifier for verification"
    )
    
    document_hash = models.CharField(
        max_length=64,
        blank=True,
        db_index=True,
        help_text="SHA-256 hash of document content"
    )
    
    document_hash_algorithm = models.CharField(
        max_length=10,
        default='sha256',
        help_text="Hash algorithm used for fingerprinting"
    )
    
    qr_code_data = models.TextField(
        blank=True,
        help_text="Embedded QR code verification data"
    )
    
    qr_code_image = models.ImageField(
        upload_to='documents/qr_codes/certificates/',
        blank=True,
        help_text="Generated QR code image"
    )
    
    signature_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Digital signature metadata"
    )
    
    signature_timestamp = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the document was digitally signed"
    )
    
    signature_valid = models.BooleanField(
        default=False,
        help_text="Whether the digital signature is valid"
    )
    
    security_features = models.JSONField(
        default=dict,
        blank=True,
        help_text="Enabled security features for this document"
    )
    
    verification_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times this document has been verified"
    )
    
    last_verified_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last verification timestamp"
    )
    
    # Revocation
    is_revoked = models.BooleanField(
        default=False,
        help_text="Whether this document has been revoked"
    )
    
    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When the document was revoked"
    )
    
    revoked_reason = models.TextField(
        blank=True,
        help_text="Reason for revocation"
    )
    
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='revoked_certificates',
        help_text="User who revoked this document"
    )
    
    # Metadata
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_certificates'
    )
    
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_certificates'
    )
    
    class Meta:
        verbose_name = 'Certificate'
        verbose_name_plural = 'Certificates'
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['document_uuid', 'status']),
            models.Index(fields=['document_hash']),
            models.Index(fields=['is_revoked', 'status']),
        ]
    
    def __str__(self):
        return f"{self.get_certificate_type_display()} - {self.student.student_id}"
    
    def compute_hash(self, content_data):
        """Compute SHA-256 hash of document content."""
        canonical = json.dumps(content_data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    
    def verify_hash(self, content_data):
        """Verify that the provided content matches the stored hash."""
        if not self.document_hash:
            return False
        computed = self.compute_hash(content_data)
        return computed == self.document_hash
    
    def revoke(self, user, reason=""):
        """Revoke this document."""
        self.is_revoked = True
        self.revoked_at = timezone.now()
        self.revoked_by = user
        self.revoked_reason = reason
        self.save()
    
    def increment_verification(self):
        """Increment verification counter."""
        self.verification_count += 1
        self.last_verified_at = timezone.now()
        self.save(update_fields=['verification_count', 'last_verified_at'])
    
    def get_verification_url(self):
        """Get the public verification URL for this document."""
        from django.conf import settings
        base_url = getattr(settings, 'VERIFICATION_BASE_URL', '')
        return f"{base_url}/verify/{self.document_uuid}"
    
    def get_security_summary(self):
        """Get a summary of security features."""
        return {
            'document_uuid': str(self.document_uuid),
            'document_hash': self.document_hash[:16] + '...' if self.document_hash else None,
            'qr_code_enabled': bool(self.qr_code_data),
            'digitally_signed': bool(self.signature_data),
            'signature_valid': self.signature_valid,
            'is_revoked': self.is_revoked,
            'verification_count': self.verification_count,
            'security_features': self.security_features,
        }


class TranscriptRequest(models.Model):
    """Requests for transcripts from students."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]
    
    student = models.ForeignKey(
        'core.StudentProfile',
        on_delete=models.CASCADE,
        related_name='transcript_requests'
    )
    
    purpose = models.TextField()
    copies_required = models.PositiveIntegerField(default=1)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # For physical copies
    delivery_address = models.TextField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    processed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_requests'
    )
    
    fee_paid = models.BooleanField(default=False)
    fee_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Transcript Request'
        verbose_name_plural = 'Transcript Requests'
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"Request #{self.id} - {self.student.student_id} ({self.status})"
