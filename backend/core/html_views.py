"""
HTML Views for Privacy Pages

Provides HTML rendering for privacy policy, terms of service, and cookie consent pages.
These are accessible as both API (JSON) and web (HTML) endpoints.
"""

from django.shortcuts import render
from django.views.generic import TemplateView
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny


class PrivacyPolicyHTMLView(TemplateView):
    """
    Render privacy policy as HTML page.
    URL: /privacy-policy/
    """
    template_name = 'core/privacy_policy.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['university_name'] = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        context['dpo_email'] = getattr(settings, 'DATA_PROTECTION_OFFICER_EMAIL', 'dpo@bmi.edu')
        context['last_updated'] = 'April 24, 2026'
        return context


class TermsOfServiceHTMLView(TemplateView):
    """
    Render terms of service as HTML page.
    URL: /terms-of-service/
    """
    template_name = 'core/terms_of_service.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['university_name'] = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        context['last_updated'] = 'April 24, 2026'
        return context


class CookieConsentHTMLView(TemplateView):
    """
    Render cookie consent management page.
    URL: /cookie-consent/
    """
    template_name = 'core/cookie_consent.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get current consent from session
        consent = self.request.session.get('cookie_consent', {})
        
        context['consent'] = {
            'essential': True,  # Always required
            'functional': consent.get('functional', False),
            'analytics': consent.get('analytics', False),
            'marketing': consent.get('marketing', False),
            'has_consented': bool(consent.get('timestamp')),
            'timestamp': consent.get('timestamp'),
        }
        
        context['university_name'] = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        return context


class PrivacyDashboardHTMLView(TemplateView):
    """
    User privacy dashboard for managing their data.
    URL: /privacy-dashboard/ (requires authentication)
    """
    template_name = 'core/privacy_dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Get user's data summary
        context['user_data'] = {
            'account_created': user.date_joined,
            'last_login': user.last_login,
            'has_student_profile': hasattr(user, 'student_profile'),
            'transcript_count': 0,
            'certificate_count': 0,
            'verification_count': 0,
        }
        
        # Get document counts if student
        if hasattr(user, 'student_profile'):
            from transcripts.models import Transcript, Certificate
            student = user.student_profile
            context['user_data']['transcript_count'] = Transcript.objects.filter(student=student).count()
            context['user_data']['certificate_count'] = Certificate.objects.filter(student=student).count()
            context['user_data']['student_id'] = student.student_id
        
        context['dpo_email'] = getattr(settings, 'DATA_PROTECTION_OFFICER_EMAIL', 'dpo@bmi.edu')
        context['university_name'] = getattr(settings, 'UNIVERSITY_NAME', 'BMI University')
        
        return context


class PrivacyPolicyAPIView(APIView):
    """
    API endpoint for privacy policy content (JSON).
    URL: /api/privacy/policy/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        policy = {
            'version': '1.0',
            'last_updated': '2026-04-24',
            'effective_date': '2026-04-24',
            'university': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
            'dpo_contact': {
                'email': getattr(settings, 'DATA_PROTECTION_OFFICER_EMAIL', 'dpo@bmi.edu'),
                'phone': '+1234567890',
                'address': 'BMI University, Data Protection Office, Main Campus',
            },
            'sections': [
                {
                    'id': 'introduction',
                    'title': 'Introduction',
                    'content': (
                        f'{getattr(settings, "UNIVERSITY_NAME", "BMI University")} is committed to protecting '
                        'your privacy and handling your data responsibly. This Privacy Policy explains '
                        'how we collect, use, store, and protect your personal information in compliance '
                        'with GDPR, FERPA, and local data protection laws.'
                    ),
                },
                {
                    'id': 'data_controller',
                    'title': 'Data Controller',
                    'content': (
                        f'{getattr(settings, "UNIVERSITY_NAME", "BMI University")} is the data controller '
                        'responsible for your personal data. Our Data Protection Officer (DPO) can be '
                        'contacted at the details provided above.'
                    ),
                },
                {
                    'id': 'data_collected',
                    'title': 'What Data We Collect',
                    'content': 'We collect the following categories of personal data:',
                    'items': [
                        'Identity Data: Name, student ID, date of birth, government ID',
                        'Contact Data: Email address, phone number, physical address',
                        'Academic Data: Enrollment records, grades, transcripts, certificates',
                        'Technical Data: IP address, browser type, login times, device information',
                        'Usage Data: System access logs, document downloads, verification attempts',
                    ],
                },
                {
                    'id': 'legal_basis',
                    'title': 'Legal Basis for Processing',
                    'content': 'We process your personal data based on the following legal grounds:',
                    'items': [
                        'Legal Obligation: Compliance with educational regulations (FERPA)',
                        'Performance of Contract: Providing educational services you enrolled in',
                        'Legitimate Interests: System security, fraud prevention, academic integrity',
                        'Consent: Marketing communications, optional features',
                    ],
                },
                {
                    'id': 'data_usage',
                    'title': 'How We Use Your Data',
                    'content': 'Your personal data is used for:',
                    'items': [
                        'Maintaining academic records and transcripts',
                        'Generating official certificates and documents',
                        'Verifying academic credentials through QR codes and digital signatures',
                        'System security and audit logging',
                        'Communication regarding academic matters',
                        'Compliance with legal and regulatory requirements',
                    ],
                },
                {
                    'id': 'data_retention',
                    'title': 'Data Retention',
                    'content': 'We retain your data for the following periods:',
                    'items': [
                        f'Academic Records: Permanent (required by law)',
                        'Transcripts & Certificates: Permanent with digital signatures',
                        'Audit Logs: 7 years (regulatory requirement)',
                        'Login Records: 1 year',
                        'Session Data: 30 days',
                        'Failed Login Attempts: 365 days',
                        'Deleted Account Data: 30 days grace period, then anonymized',
                    ],
                },
                {
                    'id': 'data_sharing',
                    'title': 'Data Sharing and Third Parties',
                    'content': (
                        'We do not sell your personal data. We may share data with: '
                        'Accreditation bodies (for verification), Government agencies (legal compliance), '
                        'Service providers (under strict data processing agreements). '
                        'All third parties are bound by confidentiality and security obligations.'
                    ),
                },
                {
                    'id': 'data_security',
                    'title': 'Data Security',
                    'content': (
                        'We implement appropriate technical and organizational measures: '
                        'Digital signatures with PKI, QR code verification, encrypted data transmission (TLS), '
                        'Access controls and authentication, Regular security audits, '
                        'Staff training on data protection.'
                    ),
                },
                {
                    'id': 'international_transfers',
                    'title': 'International Data Transfers',
                    'content': (
                        'If your data is transferred outside your country, we ensure protection through: '
                        'EU Standard Contractual Clauses (for GDPR compliance), '
                        'Adequacy decisions where applicable, '
                        'Additional security measures for sensitive data.'
                    ),
                },
                {
                    'id': 'your_rights',
                    'title': 'Your Rights',
                    'content': 'Under applicable data protection laws, you have the right to:',
                    'items': [
                        'Access: Request a copy of your personal data',
                        'Rectification: Correct inaccurate or incomplete data',
                        'Erasure: Request deletion of your data (with limitations for academic records)',
                        'Restrict Processing: Limit how we use your data',
                        'Data Portability: Receive your data in a machine-readable format',
                        'Object: Object to certain types of processing',
                        'Withdraw Consent: Change your cookie and marketing preferences',
                    ],
                    'how_to_exercise': 'Contact our DPO or use the Privacy Dashboard in your account settings.',
                },
                {
                    'id': 'cookies',
                    'title': 'Cookies and Tracking',
                    'content': (
                        'We use cookies to enhance your experience. Essential cookies are required for '
                        'system functionality. Optional cookies (analytics, preferences) require your consent. '
                        'Manage your preferences through our Cookie Consent tool.'
                    ),
                },
                {
                    'id': 'children',
                    'title': 'Children\'s Privacy',
                    'content': (
                        'Our services are intended for university students and staff. '
                        'We do not knowingly collect data from children under 13. '
                        'If you believe we have inadvertently collected such data, please contact our DPO immediately.'
                    ),
                },
                {
                    'id': 'changes',
                    'title': 'Changes to This Policy',
                    'content': (
                        'We may update this Privacy Policy periodically. Significant changes will be '
                        'communicated via email and posted on this page with the updated date. '
                        'Continued use of our services after changes constitutes acceptance.'
                    ),
                },
                {
                    'id': 'contact',
                    'title': 'Contact Us',
                    'content': (
                        'For privacy-related questions, to exercise your rights, or to file a complaint: '
                        'Email our Data Protection Officer, Submit a request through the Privacy Dashboard, '
                        'Contact your local data protection authority if unsatisfied with our response.'
                    ),
                },
            ],
            'cookies': {
                'essential': {
                    'name': 'Essential Cookies',
                    'description': 'Required for system functionality',
                    'examples': ['sessionid', 'csrftoken'],
                    'required': True,
                },
                'functional': {
                    'name': 'Functional Cookies',
                    'description': 'Remember your preferences',
                    'examples': ['language', 'theme'],
                    'required': False,
                },
                'analytics': {
                    'name': 'Analytics Cookies',
                    'description': 'Help us improve our services',
                    'examples': ['_ga', '_gid'],
                    'required': False,
                },
            },
        }
        
        return Response(policy)


class TermsOfServiceAPIView(APIView):
    """
    API endpoint for terms of service (JSON).
    URL: /api/terms-of-service/
    """
    permission_classes = [AllowAny]
    
    def get(self, request):
        terms = {
            'version': '1.0',
            'last_updated': '2026-04-24',
            'effective_date': '2026-04-24',
            'university': getattr(settings, 'UNIVERSITY_NAME', 'BMI University'),
            'sections': [
                {
                    'id': 'acceptance',
                    'title': 'Acceptance of Terms',
                    'content': (
                        'By accessing or using the BMI University Management System, you agree to be '
                        'bound by these Terms of Service. If you do not agree, you may not use the system.'
                    ),
                },
                {
                    'id': 'eligibility',
                    'title': 'Eligibility',
                    'content': (
                        'This system is available to enrolled students, faculty, staff, and authorized '
                        'administrators of BMI University. Access is provided for academic and administrative '
                        'purposes only.'
                    ),
                },
                {
                    'id': 'account_security',
                    'title': 'Account Security',
                    'content': (
                        'You are responsible for maintaining the confidentiality of your account '
                        'credentials. Notify us immediately of any unauthorized access. Do not share '
                        'your login information with others.'
                    ),
                },
                {
                    'id': 'acceptable_use',
                    'title': 'Acceptable Use',
                    'content': 'You agree to use the system only for lawful purposes and in accordance with:',
                    'items': [
                        'University policies and procedures',
                        'Applicable laws and regulations',
                        'Academic integrity standards',
                        'Respect for others\' privacy and rights',
                    ],
                    'prohibited': [
                        'Unauthorized access or attempted access to others\' accounts',
                        'Tampering with academic records or documents',
                        'Forging or altering official documents',
                        'Using the system for commercial purposes without authorization',
                        'Distribution of malware or engaging in hacking activities',
                    ],
                },
                {
                    'id': 'intellectual_property',
                    'title': 'Intellectual Property',
                    'content': (
                        'All content, software, and materials provided through this system are the '
                        'property of BMI University or its licensors. Official documents (transcripts, '
                        'certificates) are protected by digital signatures and anti-tampering measures.'
                    ),
                },
                {
                    'id': 'document_authenticity',
                    'title': 'Document Authenticity',
                    'content': (
                        'Official documents generated through this system include: '
                        'Digital signatures using PKI, QR codes for verification, '
                        'Cryptographic hashes for integrity checking, Visual security features. '
                        'Any attempt to forge or alter documents is a violation of these terms and may '
                        'result in legal action.'
                    ),
                },
                {
                    'id': 'privacy',
                    'title': 'Privacy',
                    'content': (
                        'Your use of the system is also governed by our Privacy Policy. '
                        'We collect and process your data as described therein.'
                    ),
                },
                {
                    'id': 'termination',
                    'title': 'Termination',
                    'content': (
                        'We may suspend or terminate your access for violations of these terms, '
                        'fraudulent activity, or security concerns. Upon graduation or employment '
                        'termination, access may be limited to view-only for your own records.'
                    ),
                },
                {
                    'id': 'disclaimer',
                    'title': 'Disclaimer',
                    'content': (
                        'The system is provided "as is" without warranties of any kind. While we strive '
                        'for accuracy and security, we cannot guarantee uninterrupted or error-free service.'
                    ),
                },
                {
                    'id': 'limitation_liability',
                    'title': 'Limitation of Liability',
                    'content': (
                        'To the maximum extent permitted by law, BMI University shall not be liable '
                        'for any indirect, incidental, or consequential damages arising from system use.'
                    ),
                },
                {
                    'id': 'governing_law',
                    'title': 'Governing Law',
                    'content': (
                        'These terms are governed by the laws of the jurisdiction where BMI University '
                        'is located, without regard to conflict of law principles.'
                    ),
                },
                {
                    'id': 'changes',
                    'title': 'Changes to Terms',
                    'content': (
                        'We may modify these terms at any time. Changes will be effective immediately '
                        'upon posting. Continued use after changes constitutes acceptance.'
                    ),
                },
                {
                    'id': 'contact',
                    'title': 'Contact Information',
                    'content': (
                        'For questions about these terms, contact the University Registrar or '
                        'Legal Affairs Office.'
                    ),
                },
            ],
        }
        
        return Response(terms)
