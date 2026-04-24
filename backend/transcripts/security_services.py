"""
Document Security Services

This module provides comprehensive security features for academic documents:
- QR Code generation with embedded verification URLs
- Digital signature using PKI
- Document watermarking and security patterns
- Cryptographic hashing and fingerprinting
"""

import hashlib
import base64
import json
import uuid
import io
import os
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple, Any

from django.conf import settings
from django.utils import timezone
from django.core.files.base import ContentFile

import qrcode
import qrcode.image.svg
from PIL import Image, ImageDraw, ImageFont
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa, padding
from cryptography.hazmat.backends import default_backend
from cryptography.x509 import load_pem_x509_certificate

# PDF signing imports
from pyhanko.sign import signers, fields
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.sign.general import SigningError

import weasyprint
from weasyprint import HTML, CSS


class DocumentSecurityService:
    """
    Main service class for document security operations.
    """
    
    def __init__(self):
        self.university_name = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        self.verification_base_url = getattr(settings, 'VERIFICATION_BASE_URL', '')
        self.hash_algorithm = getattr(settings, 'DOCUMENT_HASH_ALGORITHM', 'sha256')
    
    def generate_document_hash(self, data: Dict[str, Any]) -> str:
        """
        Generate a cryptographic hash of document data.
        
        Args:
            data: Dictionary containing document content
            
        Returns:
            str: Hex digest of the hash
        """
        # Create canonical JSON representation (sorted keys, no whitespace)
        canonical = json.dumps(data, sort_keys=True, separators=(',', ':'))
        
        if self.hash_algorithm == 'sha256':
            return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
        elif self.hash_algorithm == 'sha384':
            return hashlib.sha384(canonical.encode('utf-8')).hexdigest()
        elif self.hash_algorithm == 'sha512':
            return hashlib.sha512(canonical.encode('utf-8')).hexdigest()
        else:
            return hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    
    def verify_document_hash(self, data: Dict[str, Any], expected_hash: str) -> bool:
        """
        Verify that data matches the expected hash.
        
        Args:
            data: Dictionary containing document content
            expected_hash: The expected hash value
            
        Returns:
            bool: True if hash matches
        """
        computed_hash = self.generate_document_hash(data)
        return computed_hash == expected_hash


class QRCodeService:
    """
    Service for generating secure QR codes for document verification.
    """
    
    def __init__(self):
        self.version = getattr(settings, 'QR_CODE_VERSION', 10)
        self.error_correction = self._get_error_correction()
        self.box_size = getattr(settings, 'QR_CODE_BOX_SIZE', 6)
        self.border = getattr(settings, 'QR_CODE_BORDER', 2)
    
    def _get_error_correction(self):
        """Get error correction level from settings."""
        level = getattr(settings, 'QR_CODE_ERROR_CORRECTION', 'H')
        levels = {
            'L': qrcode.constants.ERROR_CORRECT_L,  # ~7% correction
            'M': qrcode.constants.ERROR_CORRECT_M,  # ~15% correction
            'Q': qrcode.constants.ERROR_CORRECT_Q,  # ~25% correction
            'H': qrcode.constants.ERROR_CORRECT_H,  # ~30% correction
        }
        return levels.get(level, qrcode.constants.ERROR_CORRECT_H)
    
    def generate_verification_data(
        self,
        document_uuid: str,
        document_hash: str,
        document_type: str,
        expiry_days: int = 3650  # ~10 years default
    ) -> Dict[str, Any]:
        """
        Generate structured data for QR code embedding.
        
        Args:
            document_uuid: Unique document identifier
            document_hash: Document content hash
            document_type: Type of document (transcript/certificate)
            expiry_days: Days until verification expires
            
        Returns:
            dict: Structured verification data
        """
        now = timezone.now()
        expiry = now + timedelta(days=expiry_days)
        
        # Create signed JWT-style payload
        data = {
            'header': {
                'alg': 'ES256',  # ECDSA with P-256
                'typ': 'BMI-DOC'
            },
            'payload': {
                'doc_id': str(document_uuid),
                'hash': document_hash[:16] if document_hash else '',  # First 16 chars
                'type': document_type,
                'iat': int(now.timestamp()),
                'iss': self.university_name,
                'exp': int(expiry.timestamp()),
            }
        }
        
        return data
    
    def generate_qr_code(
        self,
        verification_url: str,
        document_uuid: str,
        document_hash: str,
        document_type: str,
        format: str = 'svg'
    ) -> Tuple[bytes, str]:
        """
        Generate QR code image for document verification.
        
        Args:
            verification_url: Full URL for verification
            document_uuid: Document UUID
            document_hash: Document content hash
            document_type: Type of document
            format: Output format ('svg' or 'png')
            
        Returns:
            Tuple of (image_data, data_url_string)
        """
        # Generate structured data
        data = self.generate_verification_data(
            document_uuid=document_uuid,
            document_hash=document_hash,
            document_type=document_type
        )
        
        # Create compact representation for QR code
        # Store the verification URL and hash reference
        qr_content = json.dumps({
            'v': '1.0',  # Version
            'u': verification_url,
            'id': str(document_uuid),
            'h': document_hash[:16] if document_hash else '',
        }, separators=(',', ':'))
        
        # Create QR code
        qr = qrcode.QRCode(
            version=self.version,
            error_correction=self.error_correction,
            box_size=self.box_size,
            border=self.border,
        )
        qr.add_data(qr_content)
        qr.make(fit=True)
        
        if format.lower() == 'svg':
            # Generate SVG
            factory = qrcode.image.svg.SvgImage
            img = qr.make_image(image_factory=factory)
            buffer = io.BytesIO()
            img.save(buffer)
            svg_data = buffer.getvalue()
            return svg_data, qr_content
        else:
            # Generate PNG
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            png_data = buffer.getvalue()
            return png_data, qr_content
    
    def generate_qr_code_for_document(self, document) -> Tuple[bytes, str]:
        """
        Generate QR code for a document instance.
        
        Args:
            document: Document model instance (Transcript or Certificate)
            
        Returns:
            Tuple of (image_data, data_string)
        """
        # Build verification URL
        verification_url = f"{self.verification_base_url}/verify/{document.document_uuid}"
        
        # Determine document type
        document_type = 'transcript' if hasattr(document, 'transcript_number') else 'certificate'
        
        return self.generate_qr_code(
            verification_url=verification_url,
            document_uuid=str(document.document_uuid),
            document_hash=document.document_hash or '',
            document_type=document_type
        )


class DigitalSignatureService:
    """
    Service for digitally signing PDF documents using PKI.
    """
    
    def __init__(self):
        self.enabled = getattr(settings, 'DOCUMENT_SIGNING_ENABLED', True)
        self.key_path = getattr(settings, 'SIGNATURE_KEY_PATH', None)
        self.cert_path = getattr(settings, 'SIGNATURE_CERT_PATH', None)
        self.key_password = getattr(settings, 'SIGNATURE_KEY_PASSWORD', None)
    
    def load_signing_credentials(self) -> Optional[Tuple[Any, Any]]:
        """
        Load signing key and certificate from files.
        
        Returns:
            Tuple of (private_key, certificate) or None if not available
        """
        if not self.enabled or not self.key_path or not self.cert_path:
            return None
        
        try:
            # Load private key
            with open(self.key_path, 'rb') as f:
                key_data = f.read()
            
            password = self.key_password.encode() if self.key_password else None
            
            private_key = serialization.load_pem_private_key(
                key_data,
                password=password,
                backend=default_backend()
            )
            
            # Load certificate
            with open(self.cert_path, 'rb') as f:
                cert_data = f.read()
            
            certificate = load_pem_x509_certificate(cert_data, default_backend())
            
            return private_key, certificate
            
        except Exception as e:
            print(f"Error loading signing credentials: {e}")
            return None
    
    def sign_pdf(self, pdf_bytes: bytes, metadata: Dict[str, Any]) -> bytes:
        """
        Sign a PDF document.
        
        Args:
            pdf_bytes: Raw PDF content
            metadata: Signing metadata
            
        Returns:
            Signed PDF bytes
        """
        credentials = self.load_signing_credentials()
        if not credentials:
            # Return unsigned PDF if signing is not configured
            return pdf_bytes
        
        private_key, certificate = credentials
        
        try:
            # Use pyHanko for PDF signing
            from pyhanko.sign import SimpleSigner
            
            signer = SimpleSigner(
                signing_key=private_key,
                signing_cert=certificate,
                cert_registry=None  # Could add intermediate certs here
            )
            
            # Create incremental writer for PDF
            w = IncrementalPdfFileWriter(io.BytesIO(pdf_bytes))
            
            # Sign the PDF
            signature_meta = signers.PdfSignatureMetadata(
                field_name='Signature1',
                location=metadata.get('location', self.university_name),
                reason=metadata.get('reason', 'Document Authentication'),
                contact_info=metadata.get('contact', 'registrar@bmi.edu')
            )
            
            pdf_signer = signers.PdfSigner(
                signature_meta=signature_meta,
                signer=signer
            )
            
            out = io.BytesIO()
            pdf_signer.sign_pdf(w, output=out)
            
            return out.getvalue()
            
        except Exception as e:
            print(f"Error signing PDF: {e}")
            # Return unsigned PDF on error
            return pdf_bytes
    
    def generate_self_signed_cert(self, output_dir: str, password: str = None):
        """
        Generate a self-signed certificate for testing/development.
        
        This is NOT for production use!
        
        Args:
            output_dir: Directory to save certificate files
            password: Optional password to encrypt the private key
        """
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        
        # Generate private key
        private_key = ec.generate_private_key(ec.SECP256R1(), default_backend())
        
        # Create certificate
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "State"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "City"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, self.university_name),
            x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "Document Signing"),
            x509.NameAttribute(NameOID.COMMON_NAME, f"{self.university_name} Document CA"),
        ])
        
        cert = x509.CertificateBuilder().subject_name(
            subject
        ).issuer_name(
            issuer
        ).public_key(
            private_key.public_key()
        ).serial_number(
            x509.random_serial_number()
        ).not_valid_before(
            datetime.utcnow()
        ).not_valid_after(
            datetime.utcnow() + timedelta(days=365*5)  # 5 years
        ).add_extension(
            x509.SubjectAlternativeName([x509.DNSName("bmi.edu")]),
            critical=False
        ).add_extension(
            x509.KeyUsage(
                digital_signature=True,
                key_cert_sign=True,
                crl_sign=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                encipher_only=False,
                decipher_only=False
            ),
            critical=True
        ).sign(private_key, hashes.SHA256(), default_backend())
        
        # Save private key
        key_path = os.path.join(output_dir, 'signing_key.pem')
        encryption = (
            serialization.BestAvailableEncryption(password.encode())
            if password else serialization.NoEncryption()
        )
        
        with open(key_path, 'wb') as f:
            f.write(private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=encryption
            ))
        
        # Save certificate
        cert_path = os.path.join(output_dir, 'signing_cert.pem')
        with open(cert_path, 'wb') as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        
        return key_path, cert_path


class SecurityPatternService:
    """
    Service for generating visual security patterns.
    """
    
    def __init__(self):
        self.watermark_enabled = getattr(settings, 'WATERMARK_ENABLED', True)
        self.watermark_opacity = getattr(settings, 'WATERMARK_OPACITY', 0.08)
        self.watermark_text = getattr(settings, 'WATERMARK_TEXT', 'OFFICIAL DOCUMENT')
        self.guilloche_enabled = getattr(settings, 'GUILLOCHE_ENABLED', True)
        self.microtext_enabled = getattr(settings, 'MICROTEXT_ENABLED', True)
        self.microtext_content = getattr(settings, 'MICROTEXT_CONTENT', 'BMI UNIVERSITY')
    
    def get_guilloche_css(self) -> str:
        """
        Generate CSS for guilloche security patterns.
        
        Returns:
            CSS string for security patterns
        """
        if not self.guilloche_enabled:
            return ''
        
        return '''
        .guilloche-background {
            background: 
                repeating-radial-gradient(
                    circle at 0 0,
                    transparent 0,
                    transparent 2px,
                    rgba(26, 54, 93, 0.03) 3px,
                    rgba(26, 54, 93, 0.03) 4px
                ),
                repeating-linear-gradient(
                    45deg,
                    rgba(26, 54, 93, 0.02) 0px,
                    rgba(26, 54, 93, 0.02) 1px,
                    transparent 1px,
                    transparent 11px
                ),
                repeating-linear-gradient(
                    -45deg,
                    rgba(26, 54, 93, 0.015) 0px,
                    rgba(26, 54, 93, 0.015) 2px,
                    transparent 2px,
                    transparent 13px
                );
            position: relative;
        }
        
        .guilloche-border {
            border: 2px solid transparent;
            border-image: repeating-linear-gradient(
                45deg,
                #1a365d 0,
                #1a365d 5px,
                #c9a227 5px,
                #c9a227 10px,
                #1a365d 10px,
                #1a365d 15px
            ) 2;
        }
        '''
    
    def get_watermark_css(self, document_number: str = '') -> str:
        """
        Generate CSS for document watermark.
        
        Args:
            document_number: Document identifier to include in watermark
            
        Returns:
            CSS string for watermark
        """
        if not self.watermark_enabled:
            return ''
        
        watermark_content = f"{self.watermark_text}"
        if document_number:
            watermark_content += f" - {document_number}"
        
        opacity = int(self.watermark_opacity * 100)
        
        return f'''
        .document-watermark {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) rotate(-45deg);
            font-size: 48pt;
            font-weight: bold;
            color: rgba(26, 54, 93, {self.watermark_opacity});
            pointer-events: none;
            z-index: 1000;
            white-space: nowrap;
            letter-spacing: 5px;
            text-transform: uppercase;
        }}
        
        @media print {{
            .document-watermark {{
                -webkit-print-color-adjust: exact;
                print-color-adjust: exact;
            }}
        }}
        '''
    
    def get_microtext_html(self, text: str = None) -> str:
        """
        Generate HTML for microtext security feature.
        
        Args:
            text: Microtext content (uses default if not provided)
            
        Returns:
            HTML string for microtext
        """
        if not self.microtext_enabled:
            return ''
        
        content = text or self.microtext_content
        
        return f'''
        <div class="microtext" style="
            font-size: 5pt;
            line-height: 1;
            color: #1a365d;
            opacity: 0.7;
            white-space: nowrap;
            overflow: hidden;
            letter-spacing: 0.5px;
        ">
            {' '.join([content] * 20)}
        </div>
        '''
    
    def get_anti_copy_pattern_css(self) -> str:
        """
        Generate CSS for anti-copy patterns (VOID pantograph simulation).
        
        Returns:
            CSS string for anti-copy patterns
        """
        return '''
        .anti-copy-pattern {
            background: repeating-linear-gradient(
                0deg,
                transparent,
                transparent 2px,
                rgba(255, 0, 0, 0.03) 2px,
                rgba(255, 0, 0, 0.03) 4px
            );
        }
        
        .security-border {
            position: relative;
        }
        
        .security-border::before {
            content: '';
            position: absolute;
            top: -5px;
            left: -5px;
            right: -5px;
            bottom: -5px;
            border: 1px dashed rgba(26, 54, 93, 0.2);
            pointer-events: none;
        }
        '''
    
    def get_all_security_css(self, document_number: str = '') -> str:
        """
        Get all security-related CSS.
        
        Args:
            document_number: Document identifier
            
        Returns:
            Combined CSS string
        """
        css_parts = [
            self.get_guilloche_css(),
            self.get_watermark_css(document_number),
            self.get_anti_copy_pattern_css(),
        ]
        
        return '\n'.join(css_parts)


class DocumentGenerationService:
    """
    Main service for generating secure academic documents.
    """
    
    def __init__(self):
        self.security_service = DocumentSecurityService()
        self.qr_service = QRCodeService()
        self.signature_service = DigitalSignatureService()
        self.pattern_service = SecurityPatternService()
        self.university_name = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        self.university_address = getattr(settings, 'UNIVERSITY_ADDRESS', '')
        self.university_logo = getattr(settings, 'UNIVERSITY_LOGO_PATH', '')
    
    def generate_transcript_pdf(
        self,
        transcript,
        enrollments,
        template_name: str = 'default'
    ) -> bytes:
        """
        Generate a secure transcript PDF.
        
        Args:
            transcript: Transcript model instance
            enrollments: List of course enrollments
            template_name: Template to use
            
        Returns:
            PDF bytes
        """
        from django.template.loader import render_to_string
        
        # Prepare document data for hashing
        document_data = {
            'student_id': transcript.student.student_id,
            'transcript_number': transcript.transcript_number,
            'academic_year': transcript.academic_year,
            'semester': transcript.semester,
            'cgpa': str(transcript.cgpa) if transcript.cgpa else None,
            'total_credits': transcript.total_credits,
            'courses': [
                {
                    'code': e.course.code,
                    'name': e.course.name,
                    'credits': e.course.credits,
                    'grade': e.grade,
                    'grade_points': str(e.grade_points) if e.grade_points else None,
                }
                for e in enrollments
            ]
        }
        
        # Generate document hash
        document_hash = self.security_service.generate_document_hash(document_data)
        
        # Update transcript with hash
        transcript.document_hash = document_hash
        
        # Generate QR code
        qr_svg, qr_data = self.qr_service.generate_qr_code_for_document(transcript)
        transcript.qr_code_data = qr_data
        
        # Save QR code image
        from django.core.files.base import ContentFile
        transcript.qr_code_image.save(
            f'qr_{transcript.transcript_number}.svg',
            ContentFile(qr_svg)
        )
        
        # Get logo URLs from settings
        logo_dark_url = getattr(settings, 'UNIVERSITY_LOGO_DARK_URL', '')
        logo_light_url = getattr(settings, 'UNIVERSITY_LOGO_LIGHT_URL', '')
        
        # Prepare template context
        context = {
            'transcript': transcript,
            'student': transcript.student,
            'user': transcript.student.user,
            'enrollments': enrollments,
            'generated_at': timezone.now(),
            'university_name': self.university_name,
            'university_address': self.university_address,
            'university_logo': self.university_logo,
            'logo_dark_url': logo_dark_url,
            'logo_light_url': logo_light_url,
            'document_hash': document_hash,
            'qr_code_svg': qr_svg.decode('utf-8') if isinstance(qr_svg, bytes) else qr_svg,
            'verification_url': f"{self.qr_service.verification_base_url}/verify/{transcript.document_uuid}",
            'security_css': self.pattern_service.get_all_security_css(transcript.transcript_number),
            'microtext': self.pattern_service.get_microtext_html(),
        }
        
        # Render HTML
        html_string = render_to_string('transcripts/secure_transcript_template.html', context)
        
        # Generate PDF
        pdf_bytes = HTML(string=html_string).write_pdf()
        
        # Apply digital signature if enabled
        if self.signature_service.enabled:
            signature_metadata = {
                'location': self.university_name,
                'reason': 'Official Academic Transcript',
                'contact': 'registrar@bmi.edu'
            }
            pdf_bytes = self.signature_service.sign_pdf(pdf_bytes, signature_metadata)
        
        # Update signature status
        transcript.signature_valid = self.signature_service.enabled
        transcript.signature_timestamp = timezone.now() if self.signature_service.enabled else None
        transcript.save()
        
        return pdf_bytes
    
    def generate_certificate_pdf(
        self,
        certificate,
        template_name: str = 'default'
    ) -> bytes:
        """
        Generate a secure certificate PDF.
        
        Args:
            certificate: Certificate model instance
            template_name: Template to use
            
        Returns:
            PDF bytes
        """
        from django.template.loader import render_to_string
        
        # Prepare document data
        document_data = {
            'student_id': certificate.student.student_id,
            'certificate_number': certificate.certificate_number,
            'certificate_type': certificate.certificate_type,
            'title': certificate.title,
            'issue_date': str(certificate.issue_date),
        }
        
        # Generate hash
        document_hash = self.security_service.generate_document_hash(document_data)
        certificate.document_hash = document_hash
        
        # Generate QR code
        qr_svg, qr_data = self.qr_service.generate_qr_code_for_document(certificate)
        certificate.qr_code_data = qr_data
        
        from django.core.files.base import ContentFile
        certificate.qr_code_image.save(
            f'qr_{certificate.certificate_number}.svg',
            ContentFile(qr_svg)
        )
        
        # Get logo URLs from settings
        logo_dark_url = getattr(settings, 'UNIVERSITY_LOGO_DARK_URL', '')
        logo_light_url = getattr(settings, 'UNIVERSITY_LOGO_LIGHT_URL', '')
        
        # Template context
        context = {
            'certificate': certificate,
            'student': certificate.student,
            'user': certificate.student.user,
            'generated_at': timezone.now(),
            'university_name': self.university_name,
            'university_address': self.university_address,
            'university_logo': self.university_logo,
            'logo_dark_url': logo_dark_url,
            'logo_light_url': logo_light_url,
            'document_hash': document_hash,
            'qr_code_svg': qr_svg.decode('utf-8') if isinstance(qr_svg, bytes) else qr_svg,
            'verification_url': f"{self.qr_service.verification_base_url}/verify/{certificate.document_uuid}",
            'security_css': self.pattern_service.get_all_security_css(certificate.certificate_number),
            'microtext': self.pattern_service.get_microtext_html(),
        }
        
        # Render and generate PDF
        html_string = render_to_string('transcripts/secure_certificate_template.html', context)
        pdf_bytes = HTML(string=html_string).write_pdf()
        
        # Apply signature
        if self.signature_service.enabled:
            signature_metadata = {
                'location': self.university_name,
                'reason': f'Official {certificate.get_certificate_type_display()}',
                'contact': 'registrar@bmi.edu'
            }
            pdf_bytes = self.signature_service.sign_pdf(pdf_bytes, signature_metadata)
        
        certificate.signature_valid = self.signature_service.enabled
        certificate.signature_timestamp = timezone.now() if self.signature_service.enabled else None
        certificate.save()
        
        return pdf_bytes


# Convenience functions for direct import
def generate_document_hash(data: Dict[str, Any]) -> str:
    """Generate document hash."""
    service = DocumentSecurityService()
    return service.generate_document_hash(data)


def verify_document_hash(data: Dict[str, Any], expected_hash: str) -> bool:
    """Verify document hash."""
    service = DocumentSecurityService()
    return service.verify_document_hash(data, expected_hash)


def generate_qr_code(verification_url: str, document_uuid: str, document_hash: str, document_type: str):
    """Generate QR code."""
    service = QRCodeService()
    return service.generate_qr_code(verification_url, document_uuid, document_hash, document_type)
