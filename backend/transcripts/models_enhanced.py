"""
Enhanced Transcript and Certificate Models with Security Features

This module extends the base models with:
- Document hashing and fingerprinting
- Digital signature metadata
- QR code verification data
- Audit trails for all operations
- Security feature flags
"""

import hashlib
import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class SecureDocumentMixin(models.Model):
    """
    Abstract base model providing security features for all secure documents.
    """
    
    # Unique identifier for verification
    document_uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        db_index=True,
        help_text="Unique identifier for verification"
    )
    
    # Document fingerprinting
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
    
    # QR Code verification data
    qr_code_data = models.TextField(
        blank=True,
        help_text="Embedded QR code verification data"
    )
    
    qr_code_image = models.ImageField(
        upload_to='documents/qr_codes/',
        blank=True,
        help_text="Generated QR code image"
    )
    
    # Digital signature data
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
    
    # Security features enabled
    security_features = models.JSONField(
        default=dict,
        blank=True,
        help_text="Enabled security features for this document"
    )
    
    # Verification statistics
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
        related_name='revoked_%(class)s',
        help_text="User who revoked this document"
    )
    
    class Meta:
        abstract = True
    
    def compute_hash(self, content_data):
        """
        Compute SHA-256 hash of document content.
        
        Args:
            content_data: Dictionary of document data to hash
            
        Returns:
            str: Hex digest of the hash
        """
        # Create canonical JSON representation
        import json
        canonical = json.dumps(content_data, sort_keys=True, separators=(',', ':'))
        return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    
    def verify_hash(self, content_data):
        """
        Verify that the provided content matches the stored hash.
        
        Args:
            content_data: Dictionary of document data to verify
            
        Returns:
            bool: True if hash matches, False otherwise
        """
        if not self.document_hash:
            return False
        computed = self.compute_hash(content_data)
        return computed == self.document_hash
    
    def revoke(self, user, reason=""):
        """
        Revoke this document.
        
        Args:
            user: User performing the revocation
            reason: Optional reason for revocation
        """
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
        base_url = settings.VERIFICATION_BASE_URL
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


class DocumentAuditLog(models.Model):
    """
    Audit log for all document operations.
    Immutable log of document lifecycle events.
    """
    
    ACTION_TYPES = [
        ('created', 'Document Created'),
        ('generated', 'PDF Generated'),
        ('viewed', 'Document Viewed'),
        ('downloaded', 'Document Downloaded'),
        ('verified', 'Document Verified'),
        ('verified_failed', 'Verification Failed'),
        ('signed', 'Digitally Signed'),
        ('revoked', 'Document Revoked'),
        ('reissued', 'Document Reissued'),
        ('printed', 'Document Printed'),
        ('shared', 'Document Shared'),
    ]
    
    document_type = models.CharField(
        max_length=20,
        choices=[('transcript', 'Transcript'), ('certificate', 'Certificate')]
    )
    
    document_id = models.PositiveIntegerField(
        help_text="ID of the related document"
    )
    
    document_uuid = models.UUIDField(
        help_text="UUID of the document"
    )
    
    action = models.CharField(
        max_length=20,
        choices=ACTION_TYPES
    )
    
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='document_audit_logs'
    )
    
    # For verification without authentication
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of the requester"
    )
    
    user_agent = models.TextField(
        blank=True,
        help_text="User agent string"
    )
    
    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )
    
    details = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional action details"
    )
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['document_type', 'document_uuid']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['performed_by', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.action} - {self.document_type} {self.document_uuid} at {self.timestamp}"


class VerificationAttempt(models.Model):
    """
    Track verification attempts for security monitoring.
    """
    
    VERIFICATION_METHODS = [
        ('qr_scan', 'QR Code Scan'),
        ('web_portal', 'Web Verification Portal'),
        ('api_call', 'API Verification'),
        ('mobile_app', 'Mobile App'),
    ]
    
    RESULTS = [
        ('success', 'Successful'),
        ('failed_hash', 'Hash Mismatch'),
        ('revoked', 'Document Revoked'),
        ('not_found', 'Document Not Found'),
        ('expired', 'Document Expired'),
        ('rate_limited', 'Rate Limited'),
    ]
    
    document_uuid = models.UUIDField(
        null=True,
        blank=True,
        help_text="UUID of document being verified"
    )
    
    verification_method = models.CharField(
        max_length=20,
        choices=VERIFICATION_METHODS
    )
    
    result = models.CharField(
        max_length=20,
        choices=RESULTS
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )
    
    user_agent = models.TextField(blank=True)
    
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    location_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Geolocation data if available"
    )
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['document_uuid', 'timestamp']),
            models.Index(fields=['ip_address', 'timestamp']),
            models.Index(fields=['result', 'timestamp']),
        ]
    
    def __str__(self):
        return f"Verification {self.result} - {self.timestamp}"


class DocumentTemplate(models.Model):
    """
    Configurable templates for document generation.
    """
    
    TEMPLATE_TYPES = [
        ('transcript', 'Academic Transcript'),
        ('degree_certificate', 'Degree Certificate'),
        ('completion_certificate', 'Course Completion'),
        ('achievement_certificate', 'Achievement Certificate'),
    ]
    
    name = models.CharField(max_length=100)
    template_type = models.CharField(
        max_length=30,
        choices=TEMPLATE_TYPES
    )
    
    html_template = models.TextField(
        help_text="HTML template for WeasyPrint"
    )
    
    css_styles = models.TextField(
        blank=True,
        help_text="Custom CSS styles"
    )
    
    # Security feature configuration
    include_qr_code = models.BooleanField(default=True)
    include_watermark = models.BooleanField(default=True)
    include_guilloche = models.BooleanField(default=True)
    include_microtext = models.BooleanField(default=True)
    include_signature = models.BooleanField(default=True)
    
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['template_type', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.template_type})"
    
    def save(self, *args, **kwargs):
        # Ensure only one default per type
        if self.is_default:
            DocumentTemplate.objects.filter(
                template_type=self.template_type,
                is_default=True
            ).update(is_default=False)
        super().save(*args, **kwargs)


class PKICertificate(models.Model):
    """
    Store PKI certificates for document signing.
    """
    
    CERT_TYPES = [
        ('root_ca', 'Root Certificate Authority'),
        ('intermediate_ca', 'Intermediate CA'),
        ('signing', 'Document Signing Certificate'),
    ]
    
    name = models.CharField(max_length=100)
    cert_type = models.CharField(
        max_length=20,
        choices=CERT_TYPES
    )
    
    # Certificate data
    certificate_pem = models.TextField(
        help_text="PEM-encoded X.509 certificate"
    )
    
    private_key_pem = models.TextField(
        blank=True,
        help_text="Encrypted PEM-encoded private key (if applicable)"
    )
    
    # Certificate metadata
    serial_number = models.CharField(max_length=100, blank=True)
    issuer = models.TextField(blank=True)
    subject = models.TextField(blank=True)
    
    valid_from = models.DateTimeField(null=True, blank=True)
    valid_until = models.DateTimeField(null=True, blank=True)
    
    # Key algorithm info
    key_algorithm = models.CharField(
        max_length=20,
        default='ECDSA',
        help_text="RSA, ECDSA, or EdDSA"
    )
    
    key_size = models.PositiveIntegerField(
        default=256,
        help_text="Key size in bits"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'PKI Certificate'
        verbose_name_plural = 'PKI Certificates'
    
    def __str__(self):
        return f"{self.name} ({self.cert_type})"
    
    @property
    def is_expired(self):
        if not self.valid_until:
            return False
        return timezone.now() > self.valid_until
    
    @property
    def days_until_expiry(self):
        if not self.valid_until:
            return None
        delta = self.valid_until - timezone.now()
        return max(0, delta.days)


class StudentIDCard(models.Model):
    """
    Student ID Card with security features.
    """
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_id_cards'
    )
    
    card_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique ID card number"
    )
    
    academic_year = models.CharField(
        max_length=20,
        help_text="Academic year for this card (e.g., 2025-2026)"
    )
    
    issue_date = models.DateField(
        help_text="Date card was issued"
    )
    
    expiry_date = models.DateField(
        help_text="Card expiry date"
    )
    
    pdf_file = models.FileField(
        upload_to='documents/id_cards/',
        blank=True,
        help_text="Generated ID card PDF"
    )
    
    qr_code_data = models.TextField(
        blank=True,
        help_text="QR code verification data"
    )
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('expired', 'Expired'),
            ('revoked', 'Revoked'),
            ('replaced', 'Replaced'),
        ],
        default='active'
    )
    
    replaced_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replaces'
    )
    
    regenerated_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last regeneration timestamp"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-academic_year', '-created_at']
        verbose_name = 'Student ID Card'
        verbose_name_plural = 'Student ID Cards'
    
    def __str__(self):
        return f"ID Card {self.card_number} - {self.student.get_full_name()}"
    
    def is_valid(self):
        """Check if card is currently valid."""
        from django.utils import timezone
        today = timezone.now().date()
        return (
            self.status == 'active' and
            self.issue_date <= today <= self.expiry_date
        )


class AdditionalDocument(models.Model):
    """
    Additional institutional documents (admission letters, verification, etc.).
    """
    
    DOCUMENT_TYPES = [
        ('admission_letter', 'Admission Letter'),
        ('enrollment_verification', 'Enrollment Verification'),
        ('course_completion', 'Course Completion Certificate'),
        ('good_standing', 'Good Standing Letter'),
        ('leave_of_absence', 'Leave of Absence Letter'),
        ('recommendation', 'Recommendation Letter'),
        ('financial_clearance', 'Financial Clearance'),
        ('other', 'Other Document'),
    ]
    
    document_type = models.CharField(
        max_length=30,
        choices=DOCUMENT_TYPES
    )
    
    document_number = models.CharField(
        max_length=50,
        unique=True,
        db_index=True,
        help_text="Unique document number"
    )
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='additional_documents',
        null=True,
        blank=True
    )
    
    reference_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="ID of related record (application, enrollment, etc.)"
    )
    
    pdf_file = models.FileField(
        upload_to='documents/additional/',
        blank=True,
        help_text="Generated document PDF"
    )
    
    # Security features
    document_uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    
    document_hash = models.CharField(
        max_length=64,
        blank=True,
        help_text="SHA-256 hash of document content"
    )
    
    qr_code_data = models.TextField(
        blank=True,
        help_text="QR code verification data"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Document-specific metadata"
    )
    
    issue_date = models.DateField(
        default=timezone.now
    )
    
    expiry_date = models.DateField(
        null=True,
        blank=True,
        help_text="Document expiry date if applicable"
    )
    
    status = models.CharField(
        max_length=20,
        choices=[
            ('issued', 'Issued'),
            ('expired', 'Expired'),
            ('revoked', 'Revoked'),
            ('pending', 'Pending'),
        ],
        default='issued'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Additional Document'
        verbose_name_plural = 'Additional Documents'
    
    def __str__(self):
        return f"{self.get_document_type_display()} - {self.document_number}"


class DocumentSyncStatus(models.Model):
    """
    Track document synchronization status for 100% accuracy monitoring.
    """
    
    document_type = models.CharField(
        max_length=30,
        choices=[
            ('transcript', 'Transcript'),
            ('certificate', 'Certificate'),
            ('id_card', 'ID Card'),
            ('admission_letter', 'Admission Letter'),
            ('enrollment_verification', 'Enrollment Verification'),
            ('other', 'Other'),
        ]
    )
    
    document_id = models.PositiveIntegerField()
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='document_sync_status'
    )
    
    last_synced_at = models.DateTimeField(
        null=True,
        blank=True
    )
    
    sync_status = models.CharField(
        max_length=20,
        choices=[
            ('synced', 'Synced'),
            ('out_of_sync', 'Out of Sync'),
            ('error', 'Sync Error'),
            ('pending', 'Pending Sync'),
        ],
        default='pending'
    )
    
    source_hash = models.CharField(
        max_length=64,
        blank=True,
        help_text="Hash of source data"
    )
    
    document_hash = models.CharField(
        max_length=64,
        blank=True,
        help_text="Hash of generated document"
    )
    
    discrepancies = models.JSONField(
        default=list,
        blank=True,
        help_text="List of any discrepancies found"
    )
    
    last_error = models.TextField(
        blank=True,
        help_text="Last sync error message"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['document_type', 'document_id']),
            models.Index(fields=['sync_status', 'updated_at']),
            models.Index(fields=['student', 'sync_status']),
        ]
        verbose_name = 'Document Sync Status'
        verbose_name_plural = 'Document Sync Statuses'
    
    def __str__(self):
        return f"{self.document_type} {self.document_id} - {self.sync_status}"
    
    def is_accurate(self):
        """Check if document is accurate (synced with no discrepancies)."""
        return (
            self.sync_status == 'synced' and
            len(self.discrepancies) == 0 and
            self.source_hash == self.document_hash
        )
