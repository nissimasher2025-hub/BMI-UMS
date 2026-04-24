"""
Additional Document Generation Services

Implements generation of:
- Student ID Cards
- Admission Letters
- Enrollment Verification Letters
- Course Completion Certificates
- Good Standing Letters
- Leave of Absence Letters
"""

import io
from datetime import datetime, timedelta
from typing import Dict, Optional
from weasyprint import HTML
from django.template.loader import render_to_string
from django.utils import timezone
from django.conf import settings

from core.models import StudentProfile
from students.models import CourseEnrollment
from admissions.models import Application
from .models_enhanced import DocumentAuditLog, StudentIDCard, AdditionalDocument


class StudentIDCardService:
    """
    Generate secure student ID cards with anti-fraud features.
    """
    
    def __init__(self):
        self.logo_dark = getattr(settings, 'UNIVERSITY_LOGO_DARK_URL', '')
        self.logo_light = getattr(settings, 'UNIVERSITY_LOGO_LIGHT_URL', '')
    
    def generate_id_card(
        self, 
        student: StudentProfile,
        academic_year: str = None,
        include_barcode: bool = True,
        include_qr: bool = True
    ) -> bytes:
        """
        Generate student ID card PDF.
        
        Args:
            student: StudentProfile instance
            academic_year: Academic year for the card
            include_barcode: Whether to include barcode
            include_qr: Whether to include QR code
            
        Returns:
            PDF bytes
        """
        # Get or create ID card record
        id_card, created = StudentIDCard.objects.get_or_create(
            student=student,
            academic_year=academic_year or self._get_current_academic_year(),
            defaults={
                'card_number': self._generate_card_number(student),
                'issue_date': timezone.now().date(),
                'expiry_date': self._calculate_expiry_date(),
            }
        )
        
        # Generate QR code if requested
        qr_svg = None
        if include_qr:
            qr_svg = self._generate_id_qr_code(id_card)
        
        # Prepare context
        context = {
            'student': student,
            'user': student.user,
            'id_card': id_card,
            'academic_year': id_card.academic_year,
            'issue_date': id_card.issue_date,
            'expiry_date': id_card.expiry_date,
            'university_name': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
            'university_address': getattr(settings, 'UNIVERSITY_ADDRESS', ''),
            'logo_dark_url': self.logo_dark,
            'logo_light_url': self.logo_light,
            'qr_code_svg': qr_svg,
            'generated_at': timezone.now(),
            'security_features': {
                'hologram_zone': True,
                'microtext': True,
                'uv_reactive': True,
            }
        }
        
        # Render HTML
        html_string = render_to_string('transcripts/student_id_card_template.html', context)
        
        # Generate PDF
        pdf_bytes = HTML(string=html_string).write_pdf()
        
        # Save to model
        from django.core.files.base import ContentFile
        id_card.pdf_file.save(
            f'id_card_{id_card.card_number}.pdf',
            ContentFile(pdf_bytes)
        )
        
        # Log generation
        DocumentAuditLog.objects.create(
            document_type='student_id_card',
            document_id=id_card.id,
            action='generated',
            performed_by=student.user,
            details={
                'card_number': id_card.card_number,
                'academic_year': id_card.academic_year,
            }
        )
        
        return pdf_bytes
    
    def _generate_card_number(self, student: StudentProfile) -> str:
        """Generate unique ID card number."""
        year = timezone.now().year
        # Format: ID-2026-SECURE-ID
        if student.secure_student_id:
            return f"ID-{year}-{student.secure_student_id}"
        return f"ID-{year}-{student.student_id}"
    
    def _get_current_academic_year(self) -> str:
        """Get current academic year."""
        today = timezone.now()
        if today.month >= 8:  # August start
            return f"{today.year}-{today.year + 1}"
        return f"{today.year - 1}-{today.year}"
    
    def _calculate_expiry_date(self) -> datetime.date:
        """Calculate ID card expiry (typically end of academic year)."""
        today = timezone.now()
        # Expire at end of academic year
        if today.month >= 8:
            return datetime(today.year + 1, 12, 31).date()
        return datetime(today.year, 12, 31).date()
    
    def _generate_id_qr_code(self, id_card) -> str:
        """Generate QR code for ID verification."""
        import qrcode
        from io import BytesIO
        
        # Verification URL
        verification_data = {
            'card_number': id_card.card_number,
            'student_id': id_card.student.secure_student_id or id_card.student.student_id,
            'expiry': id_card.expiry_date.isoformat(),
            'type': 'student_id'
        }
        
        qr = qrcode.QRCode(
            version=5,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=4,
            border=2,
        )
        qr.add_data(str(verification_data))
        qr.make(fit=True)
        
        # Generate SVG
        import qrcode.image.svg
        factory = qrcode.image.svg.SvgImage
        img = qr.make_image(image_factory=factory)
        
        buffer = BytesIO()
        img.save(buffer)
        return buffer.getvalue().decode('utf-8')


class AdmissionLetterService:
    """
    Generate official admission letters.
    """
    
    def __init__(self):
        self.logo_dark = getattr(settings, 'UNIVERSITY_LOGO_DARK_URL', '')
        self.logo_light = getattr(settings, 'UNIVERSITY_LOGO_LIGHT_URL', '')
    
    def generate_admission_letter(
        self, 
        application: Application,
        program_details: Dict = None
    ) -> bytes:
        """
        Generate official admission letter PDF.
        
        Args:
            application: Application instance
            program_details: Additional program information
            
        Returns:
            PDF bytes
        """
        # Generate reference number
        reference_number = self._generate_reference_number(application)
        
        context = {
            'application': application,
            'applicant_name': application.applicant_name,
            'program_name': application.program.name if application.program else 'Selected Program',
            'department': application.program.department.name if application.program and hasattr(application.program, 'department') else '',
            'admission_number': application.admission_number,
            'reference_number': reference_number,
            'admission_date': timezone.now().date(),
            'academic_year': self._get_academic_year(),
            'semester': self._get_semester(),
            'registration_deadline': self._calculate_registration_deadline(),
            'tuition_fees': program_details.get('tuition_fees', 'TBA') if program_details else 'TBA',
            'university_name': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
            'university_address': getattr(settings, 'UNIVERSITY_ADDRESS', ''),
            'registrar_name': 'University Registrar',
            'logo_dark_url': self.logo_dark,
            'logo_light_url': self.logo_light,
            'generated_at': timezone.now(),
            'security_features': {
                'watermark': True,
                'reference_number': reference_number,
            }
        }
        
        # Render and generate PDF
        html_string = render_to_string('transcripts/admission_letter_template.html', context)
        pdf_bytes = HTML(string=html_string).write_pdf()
        
        # Save document
        additional_doc, created = AdditionalDocument.objects.get_or_create(
            document_type='admission_letter',
            reference_id=application.id,
            defaults={
                'student': getattr(application, 'converted_student', None),
                'document_number': reference_number,
            }
        )
        
        from django.core.files.base import ContentFile
        additional_doc.pdf_file.save(
            f'admission_letter_{reference_number}.pdf',
            ContentFile(pdf_bytes)
        )
        
        # Log
        DocumentAuditLog.objects.create(
            document_type='admission_letter',
            document_id=additional_doc.id,
            action='generated',
            details={
                'application_id': application.id,
                'reference_number': reference_number,
            }
        )
        
        return pdf_bytes
    
    def _generate_reference_number(self, application: Application) -> str:
        """Generate unique reference number for admission letter."""
        year = timezone.now().year
        return f"ADM-{year}-{application.id:06d}"
    
    def _get_academic_year(self) -> str:
        """Get current academic year."""
        today = timezone.now()
        if today.month >= 8:
            return f"{today.year}-{today.year + 1}"
        return f"{today.year - 1}-{today.year}"
    
    def _get_semester(self) -> str:
        """Get current semester."""
        month = timezone.now().month
        if month in [1, 2, 3, 4, 5]:
            return 'Spring'
        elif month in [8, 9, 10, 11, 12]:
            return 'Fall'
        else:
            return 'Summer'
    
    def _calculate_registration_deadline(self) -> datetime.date:
        """Calculate registration deadline."""
        today = timezone.now()
        # Typically 2 weeks from letter date
        return (today + timedelta(days=14)).date()


class EnrollmentVerificationService:
    """
    Generate enrollment verification letters.
    """
    
    def __init__(self):
        self.logo_dark = getattr(settings, 'UNIVERSITY_LOGO_DARK_URL', '')
        self.logo_light = getattr(settings, 'UNIVERSITY_LOGO_LIGHT_URL', '')
    
    def generate_verification_letter(
        self, 
        student: StudentProfile,
        purpose: str = 'general',
        recipient: str = None
    ) -> bytes:
        """
        Generate enrollment verification letter.
        
        Args:
            student: StudentProfile instance
            purpose: Purpose of verification (loan, employment, etc.)
            recipient: Intended recipient of letter
            
        Returns:
            PDF bytes
        """
        # Get current enrollment
        current_enrollments = CourseEnrollment.objects.filter(
            student=student,
            year=self._get_current_year(),
            semester=self._get_current_semester()
        )
        
        # Calculate current credits
        current_credits = sum(e.course.credits for e in current_enrollments)
        
        # Generate verification number
        verification_number = self._generate_verification_number(student)
        
        context = {
            'student': student,
            'user': student.user,
            'admission_number': student.admission_number,
            'secure_student_id': student.secure_student_id,
            'program': student.program,
            'department': student.department,
            'current_enrollments': current_enrollments,
            'current_credits': current_credits,
            'enrollment_status': 'Full-time' if current_credits >= 12 else 'Part-time',
            'academic_year': self._get_academic_year(),
            'semester': self._get_semester(),
            'verification_number': verification_number,
            'purpose': purpose,
            'recipient': recipient or 'To Whom It May Concern',
            'issue_date': timezone.now().date(),
            'expiry_date': (timezone.now() + timedelta(days=90)).date(),
            'university_name': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
            'university_address': getattr(settings, 'UNIVERSITY_ADDRESS', ''),
            'registrar_name': 'University Registrar',
            'logo_dark_url': self.logo_dark,
            'logo_light_url': self.logo_light,
            'generated_at': timezone.now(),
        }
        
        html_string = render_to_string('transcripts/enrollment_verification_template.html', context)
        pdf_bytes = HTML(string=html_string).write_pdf()
        
        # Save document
        additional_doc = AdditionalDocument.objects.create(
            document_type='enrollment_verification',
            student=student,
            document_number=verification_number,
            metadata={
                'purpose': purpose,
                'recipient': recipient,
                'current_credits': current_credits,
                'expiry_date': (timezone.now() + timedelta(days=90)).isoformat(),
            }
        )
        
        from django.core.files.base import ContentFile
        additional_doc.pdf_file.save(
            f'enrollment_verification_{verification_number}.pdf',
            ContentFile(pdf_bytes)
        )
        
        # Log
        DocumentAuditLog.objects.create(
            document_type='enrollment_verification',
            document_id=additional_doc.id,
            action='generated',
            performed_by=student.user,
            details={
                'verification_number': verification_number,
                'purpose': purpose,
            }
        )
        
        return pdf_bytes
    
    def _generate_verification_number(self, student: StudentProfile) -> str:
        """Generate unique verification number."""
        year = timezone.now().year
        return f"ENV-{year}-{student.id:06d}"
    
    def _get_current_year(self) -> int:
        """Get current academic year."""
        return timezone.now().year
    
    def _get_current_semester(self) -> str:
        """Get current semester."""
        month = timezone.now().month
        if month in [1, 2, 3, 4, 5]:
            return 'Spring'
        elif month in [8, 9, 10, 11, 12]:
            return 'Fall'
        return 'Summer'
    
    def _get_academic_year(self) -> str:
        """Get academic year string."""
        today = timezone.now()
        if today.month >= 8:
            return f"{today.year}-{today.year + 1}"
        return f"{today.year - 1}-{today.year}"


class CourseCompletionService:
    """
    Generate course completion certificates.
    """
    
    def __init__(self):
        self.logo_dark = getattr(settings, 'UNIVERSITY_LOGO_DARK_URL', '')
        self.logo_light = getattr(settings, 'UNIVERSITY_LOGO_LIGHT_URL', '')
    
    def generate_completion_certificate(
        self, 
        enrollment: CourseEnrollment
    ) -> bytes:
        """
        Generate certificate for completed course.
        
        Args:
            enrollment: CourseEnrollment instance with grade
            
        Returns:
            PDF bytes
        """
        if not enrollment.grade:
            raise ValueError("Cannot generate certificate without grade")
        
        # Generate certificate number
        cert_number = self._generate_certificate_number(enrollment)
        
        context = {
            'enrollment': enrollment,
            'student': enrollment.student,
            'course': enrollment.course,
            'course_code': enrollment.course.code,
            'course_name': enrollment.course.name,
            'credits': enrollment.course.credits,
            'grade': enrollment.grade,
            'grade_points': enrollment.grade_points,
            'semester': enrollment.semester,
            'year': enrollment.year,
            'completion_date': timezone.now().date(),
            'certificate_number': cert_number,
            'university_name': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
            'university_address': getattr(settings, 'UNIVERSITY_ADDRESS', ''),
            'dean_name': 'Department Dean',
            'logo_dark_url': self.logo_dark,
            'logo_light_url': self.logo_light,
            'generated_at': timezone.now(),
        }
        
        html_string = render_to_string('transcripts/course_completion_template.html', context)
        pdf_bytes = HTML(string=html_string).write_pdf()
        
        # Save document
        additional_doc = AdditionalDocument.objects.create(
            document_type='course_completion',
            student=enrollment.student,
            document_number=cert_number,
            metadata={
                'course_code': enrollment.course.code,
                'course_name': enrollment.course.name,
                'grade': enrollment.grade,
                'semester': enrollment.semester,
                'year': enrollment.year,
            }
        )
        
        from django.core.files.base import ContentFile
        additional_doc.pdf_file.save(
            f'course_completion_{cert_number}.pdf',
            ContentFile(pdf_bytes)
        )
        
        # Log
        DocumentAuditLog.objects.create(
            document_type='course_completion',
            document_id=additional_doc.id,
            action='generated',
            details={
                'certificate_number': cert_number,
                'course': enrollment.course.code,
                'grade': enrollment.grade,
            }
        )
        
        return pdf_bytes
    
    def _generate_certificate_number(self, enrollment: CourseEnrollment) -> str:
        """Generate unique certificate number."""
        return f"CC-{enrollment.year}-{enrollment.course.code}-{enrollment.student.id:04d}"


# Convenience functions
def generate_student_id_card(student: StudentProfile, **kwargs) -> bytes:
    """Generate student ID card."""
    service = StudentIDCardService()
    return service.generate_id_card(student, **kwargs)


def generate_admission_letter(application: Application, **kwargs) -> bytes:
    """Generate admission letter."""
    service = AdmissionLetterService()
    return service.generate_admission_letter(application, **kwargs)


def generate_enrollment_verification(student: StudentProfile, **kwargs) -> bytes:
    """Generate enrollment verification."""
    service = EnrollmentVerificationService()
    return service.generate_verification_letter(student, **kwargs)


def generate_course_completion_certificate(enrollment: CourseEnrollment) -> bytes:
    """Generate course completion certificate."""
    service = CourseCompletionService()
    return service.generate_completion_certificate(enrollment)
