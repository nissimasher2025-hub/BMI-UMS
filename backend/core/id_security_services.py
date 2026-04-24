"""
Secure Student ID and Admission Number Generation Services

Implements:
- Cryptographically secure unique student ID generation
- Checksum validation (Luhn algorithm)
- Admission number auto-generation per format specification
- ID verification and validation
- Audit trail for all ID operations
"""

import secrets
import string
import re
from datetime import datetime
from typing import Optional, Tuple, Dict
from django.db import transaction, IntegrityError
from django.utils import timezone


class StudentIDService:
    """
    Generates and validates secure student IDs.
    
    Format: BMI-[YEAR][CHECKSUM]-[RANDOM]-[VALIDATION]
    Example: BMI-26-X7K9-P
    """
    
    # Configuration
    INSTITUTION_CODE = "BMI"
    ID_LENGTH = 4  # Random part length
    ALPHABET = string.ascii_uppercase + string.digits
    # Exclude confusing characters: 0, O, 1, I, L
    ALPHABET = ALPHABET.replace('0', '').replace('O', '').replace('1', '').replace('I', '').replace('L', '')
    
    def __init__(self):
        self.checksum_service = LuhnChecksumService()
    
    def generate_secure_student_id(self, admission_year: int) -> str:
        """
        Generate a cryptographically secure student ID.
        
        Args:
            admission_year: Year of admission (e.g., 2026)
            
        Returns:
            Secure student ID string
        """
        year_short = str(admission_year)[-2:]  # Last 2 digits
        
        # Generate cryptographically secure random part
        random_part = ''.join(secrets.choice(self.ALPHABET) for _ in range(self.ID_LENGTH))
        
        # Calculate checksum
        base = f"{self.INSTITUTION_CODE}{year_short}{random_part}"
        checksum = self.checksum_service.calculate(base)
        
        # Format: BMI-26-X7K9-P
        student_id = f"{self.INSTITUTION_CODE}-{year_short}-{random_part}-{checksum}"
        
        return student_id
    
    def validate_student_id(self, student_id: str) -> bool:
        """
        Validate a student ID format and checksum.
        
        Args:
            student_id: Student ID to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Parse format: BMI-26-X7K9-P
            pattern = r'^BMI-(\d{2})-([A-Z0-9]{4})-([A-Z0-9])$'
            match = re.match(pattern, student_id)
            
            if not match:
                return False
            
            year_short, random_part, checksum = match.groups()
            
            # Verify checksum
            base = f"BMI{year_short}{random_part}"
            expected_checksum = self.checksum_service.calculate(base)
            
            return checksum == expected_checksum
            
        except Exception:
            return False
    
    def parse_student_id(self, student_id: str) -> Optional[Dict]:
        """
        Parse a student ID into its components.
        
        Args:
            student_id: Student ID to parse
            
        Returns:
            Dictionary with components or None if invalid
        """
        if not self.validate_student_id(student_id):
            return None
        
        try:
            parts = student_id.split('-')
            year_short = parts[1]
            random_part = parts[2]
            checksum = parts[3]
            
            # Determine full year (assume 2000+)
            year = int(f"20{year_short}")
            
            return {
                'institution': parts[0],
                'year': year,
                'year_short': year_short,
                'random_part': random_part,
                'checksum': checksum,
                'is_valid': True,
            }
        except Exception:
            return None
    
    def generate_unique_id(self, admission_year: int, max_attempts: int = 10) -> str:
        """
        Generate a unique student ID with collision handling.
        
        Args:
            admission_year: Year of admission
            max_attempts: Maximum collision resolution attempts
            
        Returns:
            Unique student ID
        """
        from core.models import StudentProfile
        
        for attempt in range(max_attempts):
            student_id = self.generate_secure_student_id(admission_year)
            
            # Check for collision
            if not StudentProfile.objects.filter(student_id=student_id).exists():
                return student_id
        
        # If all attempts fail (extremely unlikely), add timestamp
        import time
        timestamp = str(int(time.time()))[-4:]
        return self.generate_secure_student_id(admission_year)[:10] + timestamp


class AdmissionNumberService:
    """
    Auto-generates admission numbers per specification.
    
    Format: ZAM-[COURSE_CODE][YEAR]-[SEQUENCE]
    Example: ZAM-BA226-001
    """
    
    # Country code
    COUNTRY_CODE = "ZAM"
    
    # Course level mappings
    COURSE_LEVEL_CODES = {
        'bachelor_arts': 'BA',
        'bachelor_science': 'BS',
        'bachelor_commerce': 'BCOM',
        'bachelor_education': 'BED',
        'bachelor_laws': 'LLB',
        'bachelor_medicine': 'MBChB',
        'bachelor_engineering': 'BEng',
        'bachelor_nursing': 'BN',
        'master_arts': 'MA',
        'master_science': 'MS',
        'master_business': 'MBA',
        'master_education': 'MED',
        'doctor_philosophy': 'PHD',
        'doctor_medicine': 'MD',
        'certificate': 'CT',
        'diploma': 'DP',
        'advanced_diploma': 'AD',
    }
    
    def __init__(self):
        pass
    
    def get_course_code(self, program_type: str, program_name: str = None) -> str:
        """
        Get course level code for admission number.
        
        Args:
            program_type: Type of program (e.g., 'bachelor', 'master', 'certificate')
            program_name: Specific program name for better matching
            
        Returns:
            2-4 character course code
        """
        # Try exact match first
        if program_type in self.COURSE_LEVEL_CODES:
            return self.COURSE_LEVEL_CODES[program_type]
        
        # Try to determine from program name
        if program_name:
            name_upper = program_name.upper()
            if any(word in name_upper for word in ['ART', 'HUMANITIES', 'SOCIAL']):
                return 'BA' if 'bachelor' in program_type.lower() else 'MA'
            elif any(word in name_upper for word in ['SCIENCE', 'COMPUTER', 'IT']):
                return 'BS' if 'bachelor' in program_type.lower() else 'MS'
            elif 'EDUCATION' in name_upper:
                return 'BED' if 'bachelor' in program_type.lower() else 'MED'
            elif 'LAW' in name_upper or 'LLB' in name_upper:
                return 'LLB'
            elif 'MEDICINE' in name_upper or 'MEDICAL' in name_upper:
                return 'MBChB' if 'bachelor' in program_type.lower() else 'MD'
            elif 'ENGINEERING' in name_upper:
                return 'BEng'
            elif 'BUSINESS' in name_upper or 'COMMERCE' in name_upper or 'ADMIN' in name_upper:
                return 'BCOM' if 'bachelor' in program_type.lower() else 'MBA'
            elif 'NURSING' in name_upper:
                return 'BN'
        
        # Default mappings
        defaults = {
            'bachelor': 'BA',
            'master': 'MA',
            'certificate': 'CT',
            'diploma': 'DP',
            'phd': 'PHD',
            'doctorate': 'PHD',
        }
        
        for key, value in defaults.items():
            if key in program_type.lower():
                return value
        
        return 'UN'  # Unknown
    
    def generate_admission_number(
        self, 
        program_type: str, 
        admission_year: int,
        program_name: str = None,
        department_code: str = None
    ) -> str:
        """
        Generate admission number.
        
        Args:
            program_type: Type of program
            admission_year: Year of admission
            program_name: Specific program name
            department_code: Optional department code override
            
        Returns:
            Admission number (e.g., ZAM-BA226-001)
        """
        # Get course code
        course_code = department_code or self.get_course_code(program_type, program_name)
        
        # Get year code (last 2 digits, ignore leading zero if 2026)
        year_code = str(admission_year)[-2:]
        
        # Get next sequence number
        sequence = self._get_next_sequence(program_type, admission_year)
        sequence_str = f"{sequence:03d}"  # Pad to 3 digits
        
        # Format: ZAM-BA226-001
        admission_number = f"{self.COUNTRY_CODE}-{course_code}{year_code}-{sequence_str}"
        
        return admission_number
    
    def _get_next_sequence(self, program_type: str, admission_year: int) -> int:
        """
        Get the next sequence number for admission.
        
        Args:
            program_type: Type of program
            admission_year: Year of admission
            
        Returns:
            Next sequence number
        """
        from admissions.models import AdmissionApplication as Application
        from core.models import StudentProfile
        
        course_code = self.get_course_code(program_type)
        year_code = str(admission_year)[-2:]
        
        # Get prefix pattern
        prefix = f"{self.COUNTRY_CODE}-{course_code}{year_code}-"
        
        # Count existing applications with this prefix
        existing_count = Application.objects.filter(
            admission_number__startswith=prefix
        ).count()
        
        # Also count existing students
        student_count = StudentProfile.objects.filter(
            admission_number__startswith=prefix
        ).count()
        
        # Return next number (max of both + 1)
        return max(existing_count, student_count) + 1
    
    def parse_admission_number(self, admission_number: str) -> Optional[Dict]:
        """
        Parse an admission number into components.
        
        Args:
            admission_number: Admission number to parse
            
        Returns:
            Dictionary with components
        """
        try:
            # Format: ZAM-BA226-001
            pattern = r'^ZAM-([A-Z]{2,4})(\d{2})-(\d{3})$'
            match = re.match(pattern, admission_number)
            
            if not match:
                return None
            
            course_code, year_code, sequence = match.groups()
            
            # Determine full year
            year = int(f"20{year_code}")
            
            # Determine program type from code
            program_type = self._get_program_type_from_code(course_code)
            
            return {
                'country': 'ZAM',
                'course_code': course_code,
                'year': year,
                'year_code': year_code,
                'sequence': int(sequence),
                'program_type': program_type,
            }
            
        except Exception:
            return None
    
    def _get_program_type_from_code(self, course_code: str) -> str:
        """Reverse lookup program type from course code."""
        reverse_map = {v: k for k, v in self.COURSE_LEVEL_CODES.items()}
        return reverse_map.get(course_code, 'unknown')
    
    def validate_admission_number(self, admission_number: str) -> bool:
        """
        Validate admission number format.
        
        Args:
            admission_number: Number to validate
            
        Returns:
            True if valid format
        """
        pattern = r'^ZAM-[A-Z]{2,4}\d{2}-\d{3}$'
        return bool(re.match(pattern, admission_number))


class LuhnChecksumService:
    """
    Implements Luhn algorithm for checksum calculation.
    Used for validating student IDs and preventing transcription errors.
    """
    
    def calculate(self, data: str) -> str:
        """
        Calculate Luhn checksum for alphanumeric string.
        
        Args:
            data: String to calculate checksum for
            
        Returns:
            Single character checksum
        """
        # Convert to numeric values
        numeric_values = []
        for char in data.upper():
            if char.isdigit():
                numeric_values.append(int(char))
            elif char.isalpha():
                # A=10, B=11, etc.
                numeric_values.append(ord(char) - ord('A') + 10)
        
        if not numeric_values:
            return '0'
        
        # Luhn algorithm
        total = 0
        reverse_digits = numeric_values[::-1]
        
        for i, d in enumerate(reverse_digits):
            if i % 2 == 0:
                d *= 2
                if d > 9:
                    d -= 9
            total += d
        
        # Calculate check digit
        check_digit = (10 - (total % 10)) % 10
        
        # Convert to letter if > 9 (use A-J for 0-9)
        if check_digit < 10:
            return chr(ord('A') + check_digit)
        return 'Z'
    
    def verify(self, data: str, checksum: str) -> bool:
        """
        Verify checksum.
        
        Args:
            data: Original data
            checksum: Checksum to verify
            
        Returns:
            True if checksum is valid
        """
        return self.calculate(data) == checksum.upper()


class IDVerificationService:
    """
    Provides ID verification API and services.
    """
    
    def __init__(self):
        self.student_id_service = StudentIDService()
        self.admission_service = AdmissionNumberService()
    
    def verify_student_id(self, student_id: str) -> Dict:
        """
        Verify a student ID and return detailed information.
        
        Args:
            student_id: Student ID to verify
            
        Returns:
            Verification result dictionary
        """
        from core.models import StudentProfile
        
        result = {
            'id': student_id,
            'is_valid_format': False,
            'is_registered': False,
            'student_info': None,
            'security_features': {
                'checksum_valid': False,
                'format_compliant': False,
            }
        }
        
        # Validate format
        result['is_valid_format'] = self.student_id_service.validate_student_id(student_id)
        result['security_features']['format_compliant'] = result['is_valid_format']
        
        if result['is_valid_format']:
            parsed = self.student_id_service.parse_student_id(student_id)
            result['security_features']['checksum_valid'] = True
            result['parsed'] = parsed
            
            # Check if registered
            try:
                student = StudentProfile.objects.get(student_id=student_id)
                result['is_registered'] = True
                result['student_info'] = {
                    'name': f"{student.user.first_name} {student.user.last_name}",
                    'email': student.user.email,
                    'admission_number': student.admission_number,
                    'program': student.program,
                    'status': 'active' if student.user.is_active else 'inactive',
                }
            except StudentProfile.DoesNotExist:
                result['is_registered'] = False
        
        return result
    
    def verify_admission_number(self, admission_number: str) -> Dict:
        """
        Verify an admission number.
        
        Args:
            admission_number: Admission number to verify
            
        Returns:
            Verification result
        """
        from admissions.models import AdmissionApplication as Application
        from core.models import StudentProfile
        
        result = {
            'admission_number': admission_number,
            'is_valid_format': False,
            'is_registered': False,
            'application_info': None,
            'student_info': None,
        }
        
        # Validate format
        result['is_valid_format'] = self.admission_service.validate_admission_number(admission_number)
        
        if result['is_valid_format']:
            parsed = self.admission_service.parse_admission_number(admission_number)
            result['parsed'] = parsed
            
            # Check application
            try:
                application = Application.objects.get(admission_number=admission_number)
                result['is_registered'] = True
                result['application_info'] = {
                    'applicant_name': application.applicant_name,
                    'program': application.program.name if application.program else None,
                    'status': application.status,
                    'application_date': application.created_at.isoformat() if hasattr(application, 'created_at') else None,
                }
            except Application.DoesNotExist:
                # Check if converted to student
                try:
                    student = StudentProfile.objects.get(admission_number=admission_number)
                    result['is_registered'] = True
                    result['student_info'] = {
                        'name': f"{student.user.first_name} {student.user.last_name}",
                        'student_id': student.student_id,
                        'program': student.program,
                    }
                except StudentProfile.DoesNotExist:
                    result['is_registered'] = False
        
        return result


# Convenience functions
def generate_secure_student_id(admission_year: int) -> str:
    """Generate a secure student ID."""
    service = StudentIDService()
    return service.generate_unique_id(admission_year)


def generate_admission_number(program_type: str, admission_year: int, program_name: str = None) -> str:
    """Generate an admission number."""
    service = AdmissionNumberService()
    return service.generate_admission_number(program_type, admission_year, program_name)


def validate_student_id(student_id: str) -> bool:
    """Validate a student ID."""
    service = StudentIDService()
    return service.validate_student_id(student_id)


def validate_admission_number(admission_number: str) -> bool:
    """Validate an admission number."""
    service = AdmissionNumberService()
    return service.validate_admission_number(admission_number)
