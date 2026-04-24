"""
Privacy & GDPR Compliance Views

Implements data subject rights:
- Right to Access (Data Export)
- Right to Erasure (Account Deletion)
- Right to Data Portability
- Privacy Policy & Consent Management
"""

import json
from datetime import datetime, timedelta
from django.http import JsonResponse, HttpResponse
from django.views import View
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.core.serializers.json import DjangoJSONEncoder
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from transcripts.models import Transcript, Certificate, TranscriptRequest
from transcripts.models_enhanced import DocumentAuditLog
from students.models import CourseEnrollment
from .models import StudentProfile, CustomUser


class DataExportView(APIView):
    """
    GDPR Article 15: Right of Access
    
    Allows users to export all their personal data in a machine-readable format.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Export all user data as JSON."""
        user = request.user
        
        # Collect user data
        data = {
            'export_metadata': {
                'exported_at': datetime.now().isoformat(),
                'exported_by': user.email,
                'version': '1.0',
                'format': 'JSON'
            },
            'user_profile': self._get_user_data(user),
            'academic_records': self._get_academic_data(user),
            'documents': self._get_document_data(user),
            'activity_logs': self._get_activity_logs(user),
        }
        
        # Create JSON response
        response = HttpResponse(
            json.dumps(data, indent=2, cls=DjangoJSONEncoder),
            content_type='application/json'
        )
        response['Content-Disposition'] = f'attachment; filename="data_export_{user.id}_{datetime.now().strftime("%Y%m%d")}.json"'
        
        return response
    
    def _get_user_data(self, user):
        """Extract user profile data."""
        user_data = {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'date_joined': user.date_joined.isoformat() if user.date_joined else None,
            'last_login': user.last_login.isoformat() if user.last_login else None,
            'is_active': user.is_active,
            'role': user.role if hasattr(user, 'role') else None,
        }
        
        # Add student profile if applicable
        if hasattr(user, 'student_profile'):
            profile = user.student_profile
            user_data['student_profile'] = {
                'student_id': profile.student_id,
                'department': profile.department,
                'program': profile.program,
                'enrollment_date': profile.enrollment_date.isoformat() if profile.enrollment_date else None,
                'phone': profile.phone,
                'address': profile.address,
            }
        
        return user_data
    
    def _get_academic_data(self, user):
        """Extract academic records."""
        if not hasattr(user, 'student_profile'):
            return None
        
        student = user.student_profile
        
        # Get course enrollments
        enrollments = CourseEnrollment.objects.filter(student=student)
        enrollment_data = [
            {
                'course_code': e.course.code,
                'course_name': e.course.name,
                'credits': e.course.credits,
                'grade': e.grade,
                'grade_points': str(e.grade_points) if e.grade_points else None,
                'year': e.year,
                'semester': e.semester,
                'enrolled_at': e.enrolled_at.isoformat() if hasattr(e, 'enrolled_at') else None,
            }
            for e in enrollments
        ]
        
        return {
            'enrollments': enrollment_data,
            'enrollment_count': len(enrollment_data),
        }
    
    def _get_document_data(self, user):
        """Extract document records."""
        if not hasattr(user, 'student_profile'):
            return None
        
        student = user.student_profile
        
        transcripts = Transcript.objects.filter(student=student)
        certificates = Certificate.objects.filter(student=student)
        requests = TranscriptRequest.objects.filter(student=student)
        
        return {
            'transcripts': [
                {
                    'transcript_number': t.transcript_number,
                    'academic_year': t.academic_year,
                    'status': t.status,
                    'generated_at': t.generated_at.isoformat() if t.generated_at else None,
                    'document_uuid': str(t.document_uuid) if t.document_uuid else None,
                    'verification_count': t.verification_count,
                }
                for t in transcripts
            ],
            'certificates': [
                {
                    'certificate_number': c.certificate_number,
                    'certificate_type': c.certificate_type,
                    'title': c.title,
                    'issue_date': c.issue_date.isoformat() if c.issue_date else None,
                    'status': c.status,
                    'document_uuid': str(c.document_uuid) if c.document_uuid else None,
                }
                for c in certificates
            ],
            'transcript_requests': [
                {
                    'id': r.id,
                    'purpose': r.purpose,
                    'status': r.status,
                    'requested_at': r.requested_at.isoformat() if r.requested_at else None,
                }
                for r in requests
            ],
        }
    
    def _get_activity_logs(self, user):
        """Extract audit logs related to user."""
        logs = DocumentAuditLog.objects.filter(performed_by=user)[:100]
        
        return [
            {
                'action': log.action,
                'document_type': log.document_type,
                'timestamp': log.timestamp.isoformat(),
                'details': log.details,
            }
            for log in logs
        ]


class AccountDeletionView(APIView):
    """
    GDPR Article 17: Right to Erasure (Right to be Forgotten)
    
    Allows users to request account deletion with a grace period.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Request account deletion."""
        user = request.user
        reason = request.data.get('reason', '')
        confirm = request.data.get('confirm', False)
        
        if not confirm:
            return Response({
                'error': 'Confirmation required',
                'message': 'Please confirm account deletion by setting "confirm": true',
                'warning': 'This action will anonymize your account after a 30-day grace period.',
                'data_retained': [
                    'Academic records (transcripts, certificates) - required by law',
                    'Anonymized enrollment data - for statistical purposes',
                ],
                'data_deleted': [
                    'Personal information (name, email, phone, address)',
                    'Login credentials',
                    'Activity logs older than retention period',
                    'Draft/incomplete requests',
                ]
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Schedule deletion (30-day grace period)
        deletion_date = datetime.now() + timedelta(days=30)
        
        # Mark user for deletion
        user.profile_deletion_scheduled = deletion_date
        user.profile_deletion_reason = reason
        user.is_active = False  # Disable immediately
        user.save()
        
        # Log the deletion request
        DocumentAuditLog.objects.create(
            document_type='user_account',
            document_id=user.id,
            action='deletion_requested',
            performed_by=user,
            details={
                'reason': reason,
                'scheduled_deletion': deletion_date.isoformat(),
            }
        )
        
        return Response({
            'message': 'Account deletion scheduled',
            'deletion_date': deletion_date.isoformat(),
            'grace_period_days': 30,
            'cancel_url': '/api/privacy/cancel-deletion/',  # If they change their mind
            'note': 'You can cancel this request within 30 days by contacting support.'
        })


class PrivacyPolicyView(View):
    """
    Serve privacy policy content.
    """
    def get(self, request):
        policy = {
            'version': '1.0',
            'last_updated': '2026-04-24',
            'sections': {
                'introduction': {
                    'title': 'Privacy Policy',
                    'content': 'BMI University is committed to protecting your privacy...'
                },
                'data_collected': {
                    'title': 'What Data We Collect',
                    'items': [
                        'Personal identification (name, email, student ID)',
                        'Academic records (courses, grades, transcripts)',
                        'Contact information (phone, address)',
                        'Usage data (login times, IP addresses)',
                    ]
                },
                'data_usage': {
                    'title': 'How We Use Your Data',
                    'items': [
                        'Academic record management',
                        'Official document generation',
                        'Communication about university matters',
                        'Compliance with educational regulations',
                    ]
                },
                'data_retention': {
                    'title': 'Data Retention',
                    'items': [
                        'Academic records: Permanent (legal requirement)',
                        'Personal data: Until account deletion + 30 days',
                        'Audit logs: 7 years',
                        'Session data: 30 days',
                    ]
                },
                'your_rights': {
                    'title': 'Your Rights',
                    'items': [
                        'Right to Access: Export your data anytime',
                        'Right to Rectification: Update incorrect information',
                        'Right to Erasure: Request account deletion',
                        'Right to Restrict Processing: Opt-out of non-essential processing',
                        'Right to Data Portability: Download your records',
                    ]
                },
                'contact': {
                    'title': 'Contact Us',
                    'dpo_email': 'dpo@bmi.edu',
                    'dpo_phone': '+1234567890',
                    'address': 'BMI University, Data Protection Office'
                }
            }
        }
        
        return JsonResponse(policy)


class CookieConsentView(APIView):
    """
    Cookie consent management for GDPR compliance.
    """
    def get(self, request):
        """Get cookie policy and current consent status."""
        consent = request.session.get('cookie_consent', {})
        
        return Response({
            'policy': {
                'essential': {
                    'description': 'Required for the website to function',
                    'examples': ['session_cookie', 'csrf_token'],
                    'required': True,
                },
                'functional': {
                    'description': 'Enhance user experience',
                    'examples': ['language_preference', 'user_settings'],
                    'required': False,
                },
                'analytics': {
                    'description': 'Help us improve our website',
                    'examples': ['google_analytics', 'usage_stats'],
                    'required': False,
                },
            },
            'current_consent': consent,
            'consent_required': not consent.get('timestamp'),
        })
    
    def post(self, request):
        """Save cookie consent preferences."""
        preferences = request.data.get('preferences', {})
        
        consent = {
            'essential': True,  # Always required
            'functional': preferences.get('functional', False),
            'analytics': preferences.get('analytics', False),
            'marketing': preferences.get('marketing', False),
            'timestamp': datetime.now().isoformat(),
            'ip_address': self._get_client_ip(request),
        }
        
        request.session['cookie_consent'] = consent
        
        return Response({
            'message': 'Cookie preferences saved',
            'consent': consent,
        })
    
    def _get_client_ip(self, request):
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class DataBreachNotificationView(APIView):
    """
    Admin-only view for data breach notification (GDPR Article 33).
    """
    from rest_framework.permissions import IsAdminUser
    permission_classes = [IsAdminUser]
    
    def post(self, request):
        """Record a data breach and notify affected users."""
        breach_data = {
            'discovery_date': request.data.get('discovery_date'),
            'affected_users': request.data.get('affected_users', []),
            'data_types': request.data.get('data_types', []),
            'severity': request.data.get('severity', 'low'),
            'description': request.data.get('description'),
            'remediation': request.data.get('remediation'),
        }
        
        # Log the breach
        DocumentAuditLog.objects.create(
            document_type='data_breach',
            action='breach_reported',
            performed_by=request.user,
            details=breach_data,
        )
        
        # TODO: Implement actual notification system
        # - Send emails to affected users
        # - Notify supervisory authority within 72 hours if high risk
        
        return Response({
            'message': 'Data breach recorded',
            'notification_required': breach_data['severity'] in ['high', 'critical'],
            'authority_notification_deadline': '72 hours from discovery',
            'affected_users_count': len(breach_data['affected_users']),
        })


# Utility function for data retention cleanup
def cleanup_expired_data():
    """
    Periodic task to clean up expired data per retention policy.
    Run this as a daily/weekly scheduled task.
    """
    from django.conf import settings
    from django.utils import timezone
    
    # Delete old audit logs
    audit_cutoff = timezone.now() - timedelta(days=settings.AUDIT_LOG_RETENTION_DAYS)
    old_logs = DocumentAuditLog.objects.filter(timestamp__lt=audit_cutoff)
    deleted_logs = old_logs.count()
    old_logs.delete()
    
    # Anonymize deleted accounts after grace period
    grace_period = timezone.now() - timedelta(days=30)
    accounts_to_purge = CustomUser.objects.filter(
        profile_deletion_scheduled__lt=grace_period,
        is_active=False
    )
    
    for user in accounts_to_purge:
        # Anonymize personal data but keep academic records
        user.email = f"anonymized_{user.id}@deleted.bmi.edu"
        user.first_name = "Anonymized"
        user.last_name = f"User_{user.id}"
        user.set_unusable_password()
        
        if hasattr(user, 'student_profile'):
            profile = user.student_profile
            profile.phone = None
            profile.address = None
            profile.save()
        
        user.save()
    
    return {
        'audit_logs_deleted': deleted_logs,
        'accounts_anonymized': accounts_to_purge.count(),
    }
