"""
Celery tasks for core functionality.
"""
from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags

from core.models import CustomUser


@shared_task
def send_email_task(subject, message, recipient_list, html_message=None):
    """
    Send email asynchronously.
    
    Args:
        subject: Email subject
        message: Plain text message
        recipient_list: List of recipient email addresses
        html_message: HTML version of the message (optional)
    """
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=recipient_list,
        html_message=html_message,
        fail_silently=False,
    )
    return f"Email sent to {', '.join(recipient_list)}"


@shared_task
def send_welcome_email(user_id):
    """Send welcome email to new user."""
    try:
        user = CustomUser.objects.get(id=user_id)
        
        subject = 'Welcome to BMI University Management System'
        
        html_message = render_to_string('emails/welcome.html', {
            'user': user,
            'login_url': f"{settings.FRONTEND_URL}/login"
        })
        
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        
        return f"Welcome email sent to {user.email}"
    except CustomUser.DoesNotExist:
        return f"User {user_id} not found"


@shared_task
def send_password_reset_email(user_id, reset_token):
    """Send password reset email."""
    try:
        user = CustomUser.objects.get(id=user_id)
        
        subject = 'Password Reset Request'
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
        
        html_message = render_to_string('emails/password_reset.html', {
            'user': user,
            'reset_url': reset_url,
        })
        
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        
        return f"Password reset email sent to {user.email}"
    except CustomUser.DoesNotExist:
        return f"User {user_id} not found"


@shared_task
def send_grade_published_notification(student_id, course_code, grade):
    """Send notification when grade is published."""
    from core.models import StudentProfile
    
    try:
        student = StudentProfile.objects.get(student_id=student_id)
        user = student.user
        
        subject = f'Grade Published: {course_code}'
        
        html_message = render_to_string('emails/grade_published.html', {
            'student': student,
            'course_code': course_code,
            'grade': grade,
            'transcript_url': f"{settings.FRONTEND_URL}/my-transcript"
        })
        
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        
        return f"Grade notification sent to {user.email}"
    except StudentProfile.DoesNotExist:
        return f"Student {student_id} not found"


@shared_task
def send_payment_confirmation(payment_id):
    """Send payment confirmation email."""
    from finance.models import Payment
    
    try:
        payment = Payment.objects.get(id=payment_id)
        student = payment.student
        user = student.user
        
        subject = 'Payment Confirmation'
        
        html_message = render_to_string('emails/payment_confirmation.html', {
            'student': student,
            'payment': payment,
            'receipt_url': f"{settings.FRONTEND_URL}/receipts/{payment.id}"
        })
        
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        
        return f"Payment confirmation sent to {user.email}"
    except Payment.DoesNotExist:
        return f"Payment {payment_id} not found"


@shared_task
def send_attendance_alert(student_id, session_title, status):
    """Send attendance alert to student."""
    from core.models import StudentProfile
    
    try:
        student = StudentProfile.objects.get(student_id=student_id)
        user = student.user
        
        if status == 'absent':
            subject = 'Attendance Alert: Absence Recorded'
        elif status == 'late':
            subject = 'Attendance Alert: Late Arrival Recorded'
        else:
            return "No alert needed for present status"
        
        html_message = render_to_string('emails/attendance_alert.html', {
            'student': student,
            'session_title': session_title,
            'status': status,
        })
        
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
        )
        
        return f"Attendance alert sent to {user.email}"
    except StudentProfile.DoesNotExist:
        return f"Student {student_id} not found"


@shared_task
def send_bulk_email(subject, message, recipient_emails, html_message=None):
    """Send email to multiple recipients."""
    for email in recipient_emails:
        send_email_task.delay(subject, message, [email], html_message)
    
    return f"Bulk email queued for {len(recipient_emails)} recipients"


@shared_task
def cleanup_old_audit_logs(days=365):
    """Clean up audit logs older than specified days."""
    from datetime import datetime, timedelta
    from django.utils import timezone
    from core.models import AuditLog
    
    cutoff_date = timezone.now() - timedelta(days=days)
    deleted_count = AuditLog.objects.filter(timestamp__lt=cutoff_date).count()
    AuditLog.objects.filter(timestamp__lt=cutoff_date).delete()
    
    return f"Deleted {deleted_count} old audit logs"


@shared_task
def generate_daily_report():
    """Generate daily system report."""
    from datetime import date
    from core.models import CustomUser
    from admissions.models import AdmissionApplication
    from finance.models import Payment
    
    today = date.today()
    
    stats = {
        'new_users': CustomUser.objects.filter(date_joined__date=today).count(),
        'new_applications': AdmissionApplication.objects.filter(created_at__date=today).count(),
        'payments_today': Payment.objects.filter(created_at__date=today).count(),
        'date': str(today),
    }
    
    # Send to admins
    admin_emails = list(CustomUser.objects.filter(is_staff=True).values_list('email', flat=True))
    
    if admin_emails:
        subject = f'Daily System Report - {today}'
        message = f"""
        Daily System Report for {today}
        
        New Users: {stats['new_users']}
        New Applications: {stats['new_applications']}
        Payments Today: {stats['payments_today']}
        """
        
        send_email_task.delay(subject, message, admin_emails)
    
    return f"Daily report generated and sent to {len(admin_emails)} admins"
