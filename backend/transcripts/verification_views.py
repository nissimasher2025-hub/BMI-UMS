"""
Document Verification API

Public endpoints for verifying document authenticity without authentication.
"""

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.core.cache import cache
from django.conf import settings
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import AnonRateThrottle

from .models import Transcript, Certificate
from .models_enhanced import DocumentAuditLog, VerificationAttempt
from .security_services import DocumentSecurityService


class VerificationRateThrottle(AnonRateThrottle):
    """
    Rate limiter for verification endpoints.
    Prevents abuse of the verification system.
    """
    rate = '100/hour'
    scope = 'verification'


class DocumentVerificationView(APIView):
    """
    Public API endpoint for document verification.
    
    No authentication required - accessible to anyone.
    Allows third parties to verify document authenticity.
    """
    
    throttle_classes = [VerificationRateThrottle]
    
    @method_decorator(cache_page(3600))  # Cache for 1 hour
    def get(self, request, document_uuid):
        """
        Verify a document by its UUID.
        
        Returns:
            - Document details if valid
            - Error status if revoked, expired, or not found
        """
        ip_address = self._get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Try to find document as transcript
        document = None
        document_type = None
        
        try:
            document = Transcript.objects.get(document_uuid=document_uuid)
            document_type = 'transcript'
        except Transcript.DoesNotExist:
            pass
        
        # Try certificate if not found
        if not document:
            try:
                document = Certificate.objects.get(document_uuid=document_uuid)
                document_type = 'certificate'
            except Certificate.DoesNotExist:
                pass
        
        # Record verification attempt
        attempt = VerificationAttempt(
            document_uuid=document_uuid,
            verification_method='web_portal',
            ip_address=ip_address,
            user_agent=user_agent[:255] if user_agent else ''
        )
        
        # Document not found
        if not document:
            attempt.result = 'not_found'
            attempt.save()
            
            return Response(
                {
                    'valid': False,
                    'error': 'Document not found',
                    'message': 'The document you are trying to verify does not exist in our system.'
                },
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if revoked
        if document.is_revoked:
            attempt.result = 'revoked'
            attempt.save()
            
            # Update document verification stats
            document.increment_verification()
            
            return Response(
                {
                    'valid': False,
                    'error': 'Document revoked',
                    'message': 'This document has been revoked and is no longer valid.',
                    'revoked_at': document.revoked_at,
                    'revoked_reason': document.revoked_reason,
                    'document': {
                        'type': document_type,
                        'uuid': str(document.document_uuid),
                        'status': 'revoked'
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Document is valid
        attempt.result = 'success'
        attempt.save()
        
        # Update document verification stats
        document.increment_verification()
        
        # Log audit
        DocumentAuditLog.objects.create(
            document_type=document_type,
            document_id=document.id,
            document_uuid=document.document_uuid,
            action='verified',
            ip_address=ip_address,
            user_agent=user_agent[:255] if user_agent else '',
            details={
                'method': 'web_portal',
                'document_number': getattr(document, 'transcript_number', None) or 
                                 getattr(document, 'certificate_number', None)
            }
        )
        
        # Build response
        response_data = {
            'valid': True,
            'document': {
                'type': document_type,
                'uuid': str(document.document_uuid),
                'status': document.status,
                'verification_count': document.verification_count,
                'digitally_signed': document.signature_valid,
            }
        }
        
        # Add type-specific details
        if document_type == 'transcript':
            response_data['document'].update({
                'transcript_number': document.transcript_number,
                'student_name': document.student.user.get_full_name(),
                'student_id': document.student.student_id,
                'academic_year': document.academic_year,
                'semester': document.semester or None,
                'cgpa': str(document.cgpa) if document.cgpa else None,
                'total_credits': document.total_credits,
                'generated_at': document.generated_at,
                'university': {
                    'name': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
                    'verification_url': f"{getattr(settings, 'VERIFICATION_BASE_URL', '')}/verify/{document_uuid}"
                }
            })
        else:  # certificate
            response_data['document'].update({
                'certificate_number': document.certificate_number,
                'certificate_type': document.get_certificate_type_display(),
                'title': document.title,
                'student_name': document.student.user.get_full_name(),
                'student_id': document.student.student_id,
                'issue_date': document.issue_date,
                'generated_at': document.generated_at,
                'university': {
                    'name': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
                    'verification_url': f"{getattr(settings, 'VERIFICATION_BASE_URL', '')}/verify/{document_uuid}"
                }
            })
        
        return Response(response_data)
    
    def _get_client_ip(self, request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class QRVerificationView(APIView):
    """
    API endpoint for QR code verification.
    
    Decodes QR code data and verifies document.
    """
    
    throttle_classes = [VerificationRateThrottle]
    
    def post(self, request):
        """
        Verify document from QR code data.
        
        Expected payload:
        {
            "qr_data": "...",  # Raw QR code content
            "document_uuid": "..."  # Alternative: direct UUID
        }
        """
        qr_data = request.data.get('qr_data')
        document_uuid = request.data.get('document_uuid')
        
        if not qr_data and not document_uuid:
            return Response(
                {
                    'valid': False,
                    'error': 'Missing verification data',
                    'message': 'Please provide either qr_data or document_uuid'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # If QR data provided, try to parse it
        if qr_data and not document_uuid:
            try:
                import json
                qr_content = json.loads(qr_data)
                document_uuid = qr_content.get('id')
            except json.JSONDecodeError:
                # If not JSON, treat as direct URL/UUID
                if '/' in qr_data:
                    # Extract UUID from URL
                    parts = qr_data.rstrip('/').split('/')
                    document_uuid = parts[-1] if parts else None
                else:
                    document_uuid = qr_data
        
        if not document_uuid:
            return Response(
                {
                    'valid': False,
                    'error': 'Invalid verification data',
                    'message': 'Could not extract document identifier from provided data'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Use the GET endpoint for actual verification
        return self._verify_by_uuid(request, document_uuid)
    
    def _verify_by_uuid(self, request, document_uuid):
        """Internal method to verify by UUID."""
        ip_address = self._get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Try to find document
        document = None
        document_type = None
        
        try:
            document = Transcript.objects.get(document_uuid=document_uuid)
            document_type = 'transcript'
        except Transcript.DoesNotExist:
            pass
        
        if not document:
            try:
                document = Certificate.objects.get(document_uuid=document_uuid)
                document_type = 'certificate'
            except Certificate.DoesNotExist:
                pass
        
        # Record attempt
        attempt = VerificationAttempt(
            document_uuid=document_uuid,
            verification_method='qr_scan',
            ip_address=ip_address,
            user_agent=user_agent[:255] if user_agent else ''
        )
        
        if not document:
            attempt.result = 'not_found'
            attempt.save()
            return Response(
                {'valid': False, 'error': 'Document not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if document.is_revoked:
            attempt.result = 'revoked'
            attempt.save()
            document.increment_verification()
            return Response(
                {
                    'valid': False,
                    'error': 'Document revoked',
                    'revoked_at': document.revoked_at
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Success
        attempt.result = 'success'
        attempt.save()
        document.increment_verification()
        
        return Response({
            'valid': True,
            'document_type': document_type,
            'document_uuid': str(document.document_uuid),
            'student_name': document.student.user.get_full_name(),
            'university': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
        })
    
    def _get_client_ip(self, request):
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class DocumentHashVerificationView(APIView):
    """
    Advanced verification endpoint that checks document content hash.
    
    Allows cryptographic verification that document content has not been altered.
    """
    
    throttle_classes = [VerificationRateThrottle]
    
    def post(self, request):
        """
        Verify document hash matches expected content.
        
        Payload:
        {
            "document_uuid": "...",
            "document_hash": "...",  # Optional: verify specific hash
            "content_data": {...}     # Optional: verify against content
        }
        """
        document_uuid = request.data.get('document_uuid')
        provided_hash = request.data.get('document_hash')
        content_data = request.data.get('content_data')
        
        if not document_uuid:
            return Response(
                {'valid': False, 'error': 'document_uuid is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Find document
        document = None
        document_type = None
        
        try:
            document = Transcript.objects.get(document_uuid=document_uuid)
            document_type = 'transcript'
        except Transcript.DoesNotExist:
            pass
        
        if not document:
            try:
                document = Certificate.objects.get(document_uuid=document_uuid)
                document_type = 'certificate'
            except Certificate.DoesNotExist:
                pass
        
        if not document:
            return Response(
                {'valid': False, 'error': 'Document not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        if document.is_revoked:
            return Response(
                {
                    'valid': False,
                    'error': 'Document revoked',
                    'document': {
                        'uuid': str(document.document_uuid),
                        'status': 'revoked'
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Hash verification
        security_service = DocumentSecurityService()
        
        # If content data provided, verify against stored hash
        if content_data:
            hash_valid = security_service.verify_document_hash(
                content_data,
                document.document_hash
            )
            
            if not hash_valid:
                # Record failed verification
                VerificationAttempt.objects.create(
                    document_uuid=document_uuid,
                    verification_method='api_call',
                    result='failed_hash',
                    ip_address=self._get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')[:255]
                )
                
                return Response(
                    {
                        'valid': False,
                        'error': 'Hash mismatch',
                        'message': 'Document content does not match stored hash. Document may have been tampered with.',
                        'document': {
                            'uuid': str(document.document_uuid),
                            'stored_hash': document.document_hash[:16] + '...',
                        }
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # If specific hash provided, verify matches
        if provided_hash and provided_hash != document.document_hash:
            return Response(
                {
                    'valid': False,
                    'error': 'Hash mismatch',
                    'message': 'Provided hash does not match document hash'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Record successful verification
        VerificationAttempt.objects.create(
            document_uuid=document_uuid,
            verification_method='api_call',
            result='success',
            ip_address=self._get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')[:255]
        )
        
        document.increment_verification()
        
        return Response({
            'valid': True,
            'hash_verified': bool(content_data or provided_hash),
            'document': {
                'type': document_type,
                'uuid': str(document.document_uuid),
                'hash': document.document_hash[:32] + '...',
                'digitally_signed': document.signature_valid,
            }
        })
    
    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class BulkVerificationView(APIView):
    """
    Bulk verification endpoint for verifying multiple documents at once.
    
    Useful for employers or institutions verifying multiple credentials.
    """
    
    throttle_classes = [AnonRateThrottle]
    
    def post(self, request):
        """
        Verify multiple documents.
        
        Payload:
        {
            "documents": [
                {"uuid": "...", "type": "transcript"},
                {"uuid": "...", "type": "certificate"}
            ]
        }
        """
        documents = request.data.get('documents', [])
        
        if not documents or len(documents) > 50:  # Max 50 at a time
            return Response(
                {
                    'error': 'Invalid request',
                    'message': 'Provide 1-50 documents to verify'
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        results = []
        
        for doc_ref in documents:
            uuid = doc_ref.get('uuid')
            doc_type = doc_ref.get('type')
            
            if not uuid:
                results.append({
                    'uuid': None,
                    'valid': False,
                    'error': 'Missing UUID'
                })
                continue
            
            # Try to find document
            document = None
            found_type = None
            
            if not doc_type or doc_type == 'transcript':
                try:
                    document = Transcript.objects.get(document_uuid=uuid)
                    found_type = 'transcript'
                except Transcript.DoesNotExist:
                    pass
            
            if not document and (not doc_type or doc_type == 'certificate'):
                try:
                    document = Certificate.objects.get(document_uuid=uuid)
                    found_type = 'certificate'
                except Certificate.DoesNotExist:
                    pass
            
            if not document:
                results.append({
                    'uuid': uuid,
                    'valid': False,
                    'error': 'Document not found'
                })
                continue
            
            if document.is_revoked:
                results.append({
                    'uuid': uuid,
                    'valid': False,
                    'status': 'revoked',
                    'error': 'Document has been revoked'
                })
                continue
            
            results.append({
                'uuid': uuid,
                'valid': True,
                'type': found_type,
                'student_name': document.student.user.get_full_name(),
                'status': document.status,
                'digitally_signed': document.signature_valid
            })
        
        return Response({
            'verified_at': timezone.now(),
            'total': len(documents),
            'valid': sum(1 for r in results if r.get('valid')),
            'invalid': sum(1 for r in results if not r.get('valid')),
            'results': results
        })
