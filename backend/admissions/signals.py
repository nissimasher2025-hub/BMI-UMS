from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db import transaction
from .models import AdmissionApplication


@receiver(post_save, sender=AdmissionApplication)
def handle_application_accepted(sender, instance, created, **kwargs):
    """
    Signal handler for when an application is accepted.
    Creates student profile and fee structure automatically.
    """
    if not created and instance.status == 'accepted':
        # Import here to avoid circular imports
        from students.models import StudentProfile
        from finance.models import StudentFee, FeeStructure
        
        # Use transaction to ensure all or nothing
        with transaction.atomic():
            # Check if student profile already exists
            if not hasattr(instance.applicant, 'student_profile'):
                # Generate student ID
                last_student = StudentProfile.objects.order_by('-id').first()
                next_id = 1 if not last_student else last_student.id + 1
                student_id = f"BMI-{next_id:06d}"
                
                # Create student profile
                student_profile = StudentProfile.objects.create(
                    user=instance.applicant,
                    student_id=student_id,
                    program=instance.get_program_display(),
                    department=instance.get_program_display().split()[-1]  # Simplified logic
                )
                
                # Create initial fee structure
                try:
                    fee_structure = FeeStructure.objects.get(program=instance.program)
                    StudentFee.objects.create(
                        student=student_profile,
                        amount_due=fee_structure.amount,
                        semester=fee_structure.semester
                    )
                except FeeStructure.DoesNotExist:
                    # Log warning - no fee structure exists for this program
                    pass
                
                # TODO: Send welcome email to student
                # TODO: Enroll in first semester courses (optional)
