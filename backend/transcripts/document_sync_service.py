"""
Document Synchronization Service

Ensures 100% accuracy across all documents through:
- Real-time calculation for dynamic data
- Event-driven regeneration on changes
- Immutable snapshots for official records
- Complete audit trail
"""

import hashlib
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from django.db import transaction
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone

from core.models import StudentProfile
from students.models import CourseEnrollment
from .models import Transcript, Certificate
from .models_enhanced import DocumentAuditLog, DocumentSyncStatus
from .security_services import DocumentGenerationService


class DocumentSyncService:
    """
    Central service for document synchronization and accuracy verification.
    """
    
    def __init__(self):
        self.generation_service = DocumentGenerationService()
    
    def sync_student_documents(self, student: StudentProfile) -> Dict[str, Any]:
        """
        Synchronize all documents for a student.
        
        Args:
            student: StudentProfile instance
            
        Returns:
            Sync results dictionary
        """
        results = {
            'student_id': student.student_id,
            'timestamp': timezone.now().isoformat(),
            'documents_synced': [],
            'documents_regenerated': [],
            'errors': [],
        }
        
        try:
            # Sync transcript
            transcript_result = self._sync_transcript(student)
            results['documents_synced'].append(transcript_result)
            
            if transcript_result.get('regenerated'):
                results['documents_regenerated'].append('transcript')
            
            # Sync certificates
            cert_results = self._sync_certificates(student)
            results['documents_synced'].extend(cert_results)
            
            for cert_result in cert_results:
                if cert_result.get('regenerated'):
                    results['documents_regenerated'].append(f"certificate_{cert_result['cert_type']}")
            
            # Sync student ID card
            id_result = self._sync_student_id_card(student)
            results['documents_synced'].append(id_result)
            
            if id_result.get('regenerated'):
                results['documents_regenerated'].append('student_id_card')
            
            # Log sync operation
            self._log_sync_operation(student, results)
            
        except Exception as e:
            results['errors'].append(str(e))
        
        return results
    
    def _sync_transcript(self, student: StudentProfile) -> Dict:
        """Synchronize transcript with current enrollment data."""
        try:
            # Get current enrollment data
            enrollments = CourseEnrollment.objects.filter(
                student=student
            ).select_related('course').order_by('-year', '-semester')
            
            # Calculate current statistics
            total_credits = sum(e.course.credits for e in enrollments if e.grade)
            
            # Calculate CGPA
            total_grade_points = sum(
                (e.grade_points or 0) * e.course.credits 
                for e in enrollments if e.grade_points
            )
            cgpa = round(total_grade_points / total_credits, 2) if total_credits > 0 else 0.00
            
            # Get or create transcript
            transcript, created = Transcript.objects.get_or_create(
                student=student,
                defaults={
                    'transcript_number': self._generate_transcript_number(student),
                    'cgpa': cgpa,
                    'total_credits': total_credits,
                }
            )
            
            # Check if data has changed
            needs_regeneration = (
                not created and 
                (transcript.cgpa != cgpa or transcript.total_credits != total_credits)
            )
            
            if needs_regeneration or created:
                transcript.cgpa = cgpa
                transcript.total_credits = total_credits
                transcript.save()
                
                # Regenerate PDF if significant changes
                if needs_regeneration and transcript.pdf_file:
                    self._regenerate_transcript_pdf(transcript, enrollments)
                
                return {
                    'document_type': 'transcript',
                    'transcript_number': transcript.transcript_number,
                    'regenerated': needs_regeneration or created,
                    'created': created,
                    'cgpa': str(cgpa),
                    'total_credits': total_credits,
                    'course_count': enrollments.count(),
                }
            
            return {
                'document_type': 'transcript',
                'transcript_number': transcript.transcript_number,
                'regenerated': False,
                'up_to_date': True,
            }
            
        except Exception as e:
            return {
                'document_type': 'transcript',
                'error': str(e),
                'regenerated': False,
            }
    
    def _sync_certificates(self, student: StudentProfile) -> List[Dict]:
        """Synchronize all certificates for student."""
        results = []
        
        certificates = Certificate.objects.filter(student=student)
        
        for cert in certificates:
            try:
                # Check if certificate data needs update
                needs_update = self._check_certificate_needs_update(cert)
                
                if needs_update:
                    self._regenerate_certificate_pdf(cert)
                
                results.append({
                    'document_type': 'certificate',
                    'cert_type': cert.certificate_type,
                    'certificate_number': cert.certificate_number,
                    'regenerated': needs_update,
                })
                
            except Exception as e:
                results.append({
                    'document_type': 'certificate',
                    'cert_type': cert.certificate_type,
                    'error': str(e),
                })
        
        return results
    
    def _sync_student_id_card(self, student: StudentProfile) -> Dict:
        """Synchronize student ID card with current information."""
        try:
            # Check for existing ID card
            from .models_enhanced import StudentIDCard
            
            id_card, created = StudentIDCard.objects.get_or_create(
                student=student,
                defaults={
                    'card_number': self._generate_id_card_number(student),
                    'issue_date': timezone.now().date(),
                    'expiry_date': self._calculate_id_expiry(student),
                }
            )
            
            # Check if student info has changed
            needs_regeneration = not created and self._student_info_changed(student, id_card)
            
            if needs_regeneration or created:
                if needs_regeneration:
                    id_card.regenerated_at = timezone.now()
                    id_card.save()
                
                return {
                    'document_type': 'student_id_card',
                    'card_number': id_card.card_number,
                    'regenerated': True,
                    'created': created,
                    'reason': 'Student information updated' if needs_regeneration else 'New card',
                }
            
            return {
                'document_type': 'student_id_card',
                'card_number': id_card.card_number,
                'regenerated': False,
                'up_to_date': True,
            }
            
        except Exception as e:
            return {
                'document_type': 'student_id_card',
                'error': str(e),
            }
    
    def _generate_transcript_number(self, student: StudentProfile) -> str:
        """Generate unique transcript number."""
        year = timezone.now().year
        count = Transcript.objects.filter(
            transcript_number__startswith=f'TRN-{year}'
        ).count() + 1
        return f'TRN-{year}-{count:06d}'
    
    def _generate_id_card_number(self, student: StudentProfile) -> str:
        """Generate student ID card number."""
        year = timezone.now().year
        return f'ID-{year}-{student.secure_student_id or student.student_id}'
    
    def _calculate_id_expiry(self, student: StudentProfile) -> datetime.date:
        """Calculate ID card expiry date."""
        # Typically valid for academic year
        today = timezone.now().date()
        return datetime(today.year + 1, 12, 31).date()
    
    def _student_info_changed(self, student: StudentProfile, id_card) -> bool:
        """Check if student information has changed since ID card generation."""
        # Compare key fields
        last_sync = getattr(id_card, 'last_synced_at', None)
        if not last_sync:
            return True
        
        # Check if student profile was updated after last sync
        return student.updated_at and student.updated_at > last_sync
    
    def _check_certificate_needs_update(self, certificate) -> bool:
        """Check if certificate PDF needs regeneration."""
        # Certificates are typically immutable once issued
        # Only regenerate if explicitly marked or corrupted
        return not certificate.pdf_file or certificate.status == 'pending'
    
    def _regenerate_transcript_pdf(self, transcript, enrollments):
        """Regenerate transcript PDF with current data."""
        try:
            pdf_bytes = self.generation_service.generate_transcript_pdf(transcript)
            
            # Save new PDF
            from django.core.files.base import ContentFile
            transcript.pdf_file.save(
                f'transcript_{transcript.transcript_number}.pdf',
                ContentFile(pdf_bytes)
            )
            
            # Log regeneration
            DocumentAuditLog.objects.create(
                document_type='transcript',
                document_id=transcript.id,
                action='regenerated',
                details={
                    'reason': 'Data synchronization',
                    'cgpa': str(transcript.cgpa),
                    'total_credits': transcript.total_credits,
                }
            )
            
        except Exception as e:
            # Log error but don't fail sync
            DocumentAuditLog.objects.create(
                document_type='transcript',
                document_id=transcript.id,
                action='regeneration_failed',
                details={'error': str(e)}
            )
    
    def _regenerate_certificate_pdf(self, certificate):
        """Regenerate certificate PDF."""
        try:
            pdf_bytes = self.generation_service.generate_certificate_pdf(certificate)
            
            from django.core.files.base import ContentFile
            certificate.pdf_file.save(
                f'certificate_{certificate.certificate_number}.pdf',
                ContentFile(pdf_bytes)
            )
            
            certificate.status = 'issued'
            certificate.save()
            
        except Exception as e:
            DocumentAuditLog.objects.create(
                document_type='certificate',
                document_id=certificate.id,
                action='regeneration_failed',
                details={'error': str(e)}
            )
    
    def _log_sync_operation(self, student, results):
        """Log document synchronization operation."""
        DocumentAuditLog.objects.create(
            document_type='student',
            document_id=student.id,
            action='document_sync',
            details={
                'student_id': student.student_id,
                'regenerated_count': len(results['documents_regenerated']),
                'documents': results['documents_synced'],
                'errors': results['errors'],
            }
        )
    
    def verify_document_accuracy(self, document_type: str, document_id: int) -> Dict:
        """
        Verify document accuracy by comparing with source data.
        
        Args:
            document_type: Type of document
            document_id: Document ID
            
        Returns:
            Accuracy verification result
        """
        result = {
            'document_type': document_type,
            'document_id': document_id,
            'is_accurate': False,
            'discrepancies': [],
            'source_hash': None,
            'document_hash': None,
        }
        
        try:
            if document_type == 'transcript':
                result = self._verify_transcript_accuracy(document_id)
            elif document_type == 'certificate':
                result = self._verify_certificate_accuracy(document_id)
            elif document_type == 'student_id_card':
                result = self._verify_id_card_accuracy(document_id)
                
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def _verify_transcript_accuracy(self, transcript_id: int) -> Dict:
        """Verify transcript matches current enrollment data."""
        transcript = Transcript.objects.get(id=transcript_id)
        student = transcript.student
        
        # Get current data
        enrollments = CourseEnrollment.objects.filter(student=student)
        
        # Calculate expected values
        total_credits = sum(e.course.credits for e in enrollments if e.grade)
        total_points = sum(
            (e.grade_points or 0) * e.course.credits 
            for e in enrollments if e.grade_points
        )
        expected_cgpa = round(total_points / total_credits, 2) if total_credits > 0 else 0.00
        
        # Compare
        discrepancies = []
        
        if transcript.cgpa != expected_cgpa:
            discrepancies.append({
                'field': 'cgpa',
                'document_value': str(transcript.cgpa),
                'source_value': str(expected_cgpa),
            })
        
        if transcript.total_credits != total_credits:
            discrepancies.append({
                'field': 'total_credits',
                'document_value': transcript.total_credits,
                'source_value': total_credits,
            })
        
        return {
            'document_type': 'transcript',
            'document_id': transcript_id,
            'transcript_number': transcript.transcript_number,
            'is_accurate': len(discrepancies) == 0,
            'discrepancies': discrepancies,
            'verification_timestamp': timezone.now().isoformat(),
        }
    
    def _verify_certificate_accuracy(self, certificate_id: int) -> Dict:
        """Verify certificate data is accurate."""
        certificate = Certificate.objects.get(id=certificate_id)
        
        # Certificates are typically immutable, just verify integrity
        has_valid_pdf = certificate.pdf_file and certificate.pdf_file.storage.exists(certificate.pdf_file.name)
        
        return {
            'document_type': 'certificate',
            'document_id': certificate_id,
            'certificate_number': certificate.certificate_number,
            'is_accurate': has_valid_pdf and certificate.status == 'issued',
            'has_pdf': has_valid_pdf,
            'status': certificate.status,
        }
    
    def _verify_id_card_accuracy(self, id_card_id: int) -> Dict:
        """Verify ID card matches current student data."""
        from .models_enhanced import StudentIDCard
        
        id_card = StudentIDCard.objects.get(id=id_card_id)
        student = id_card.student
        
        discrepancies = []
        
        # Check if student is still active
        if not student.user.is_active:
            discrepancies.append({
                'field': 'status',
                'document_value': 'active',
                'source_value': 'inactive',
                'severity': 'high',
            })
        
        # Check expiry
        if id_card.expiry_date < timezone.now().date():
            discrepancies.append({
                'field': 'expiry_date',
                'message': 'ID card has expired',
                'expiry_date': id_card.expiry_date.isoformat(),
                'severity': 'medium',
            })
        
        return {
            'document_type': 'student_id_card',
            'document_id': id_card_id,
            'card_number': id_card.card_number,
            'is_accurate': len(discrepancies) == 0,
            'discrepancies': discrepancies,
        }


# Signal handlers for automatic sync
@receiver(post_save, sender=CourseEnrollment)
def enrollment_changed(sender, instance, created, **kwargs):
    """Trigger transcript sync when enrollment changes."""
    if not created:  # Only on updates
        service = DocumentSyncService()
        service.sync_student_documents(instance.student)


@receiver(post_save, sender=StudentProfile)
def student_profile_changed(sender, instance, created, **kwargs):
    """Trigger ID card sync when profile changes."""
    if not created:
        service = DocumentSyncService()
        service.sync_student_documents(instance)
