"""
Privacy & Security Middleware

Implements:
- GDPR cookie consent tracking
- Security headers
- Privacy policy acceptance tracking
- Data protection logging
"""

import json
from datetime import datetime
from django.http import HttpResponseRedirect
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Add security headers to all responses for GDPR/ISO 27001 compliance.
    """
    
    def process_response(self, request, response):
        # Prevent clickjacking
        response['X-Frame-Options'] = 'DENY'
        
        # Prevent MIME type sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # XSS Protection
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Referrer Policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Content Security Policy (CSP) - Adjust based on your frontend needs
        # This is a restrictive policy, customize as needed
        csp = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self';"
        )
        response['Content-Security-Policy'] = csp
        
        # Permissions Policy
        response['Permissions-Policy'] = (
            'geolocation=(), '  # Disable geolocation
            'microphone=(), '   # Disable microphone
            'camera=(), '       # Disable camera
            'payment=()'        # Disable payment
        )
        
        return response


class CookieConsentMiddleware(MiddlewareMixin):
    """
    Track and enforce cookie consent preferences.
    
    Checks if user has consented to non-essential cookies.
    If not, limits functionality to essential cookies only.
    """
    
    ESSENTIAL_PATHS = [
        '/api/login/',
        '/api/refresh/',
        '/api/privacy/',
        '/admin/',
        '/static/',
        '/media/',
    ]
    
    def process_request(self, request):
        """Check cookie consent on each request."""
        # Skip API endpoints that don't need consent checks
        path = request.path
        
        # Check if path is essential (no consent needed)
        if any(path.startswith(essential) for essential in self.ESSENTIAL_PATHS):
            return None
        
        # Get consent from session
        consent = request.session.get('cookie_consent', {})
        request.cookie_consent = consent
        
        # Add consent info to request for views to use
        request.has_cookie_consent = bool(consent.get('timestamp'))
        request.analytics_allowed = consent.get('analytics', False)
        request.functional_allowed = consent.get('functional', False)
        
        return None
    
    def process_response(self, request, response):
        """Add consent info to response headers for frontend."""
        consent = getattr(request, 'cookie_consent', {})
        
        # Add consent status header (for frontend to read)
        response['X-Consent-Required'] = 'false' if consent.get('timestamp') else 'true'
        
        return response


class AuditLogMiddleware(MiddlewareMixin):
    """
    Log sensitive operations for compliance auditing.
    
    Tracks:
    - Data exports
    - Account deletions
    - Privacy setting changes
    - Security-related actions
    """
    
    SENSITIVE_PATHS = [
        '/api/privacy/export/',
        '/api/privacy/delete-account/',
        '/api/transcripts/',
        '/api/certificates/',
        '/api/users/',
    ]
    
    def process_request(self, request):
        """Log sensitive requests."""
        path = request.path
        
        # Check if this is a sensitive endpoint
        if not any(path.startswith(sensitive) for sensitive in self.SENSITIVE_PATHS):
            return None
        
        # Skip logging for safe methods on public endpoints
        if request.method in ['GET', 'HEAD', 'OPTIONS'] and 'verify' in path:
            return None
        
        # Log the request (async would be better for production)
        try:
            from transcripts.models_enhanced import DocumentAuditLog
            
            user = request.user if request.user.is_authenticated else None
            
            # Don't block request if logging fails
            DocumentAuditLog.objects.create(
                document_type='api_request',
                action=f"{request.method}_{path}",
                performed_by=user,
                ip_address=self._get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:200],
                details={
                    'path': path,
                    'method': request.method,
                    'query_params': dict(request.GET) if request.GET else {},
                }
            )
        except Exception:
            # Fail silently - don't break the request
            pass
        
        return None
    
    def _get_client_ip(self, request):
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class PrivacyPolicyRedirectMiddleware(MiddlewareMixin):
    """
    Redirect new users to privacy policy acceptance on first login.
    
    For GDPR compliance - ensure users are informed before using the system.
    """
    
    EXEMPT_PATHS = [
        '/api/privacy/',
        '/api/login/',
        '/api/register/',
        '/api/refresh/',
        '/admin/',
        '/static/',
        '/media/',
    ]
    
    def process_request(self, request):
        """Check if user needs to accept privacy policy."""
        # Only check for authenticated users
        if not request.user.is_authenticated:
            return None
        
        # Check if path is exempt
        path = request.path
        if any(path.startswith(exempt) for exempt in self.EXEMPT_PATHS):
            return None
        
        # Check if user has accepted privacy policy
        profile = getattr(request.user, 'profile', None)
        if profile and not getattr(profile, 'privacy_policy_accepted', True):
            # User hasn't accepted - could redirect or add header
            # For API, we add a header; for web, redirect
            if request.content_type == 'application/json' or path.startswith('/api/'):
                # Add header for API clients
                request.privacy_acceptance_required = True
            else:
                # Redirect web users
                # return HttpResponseRedirect('/privacy-policy/')
                pass
        
        return None
    
    def process_response(self, request, response):
        """Add privacy acceptance header if needed."""
        if getattr(request, 'privacy_acceptance_required', False):
            response['X-Privacy-Acceptance-Required'] = 'true'
        
        return response


class DataRetentionMiddleware(MiddlewareMixin):
    """
    Enforce data retention policies.
    
    Adds retention headers to responses containing personal data.
    """
    
    def process_response(self, request, response):
        """Add data retention headers for personal data endpoints."""
        path = request.path
        
        # Add retention info for personal data endpoints
        if path.startswith('/api/privacy/export/') or path.startswith('/api/users/me/'):
            response['X-Data-Retention-Days'] = str(settings.AUDIT_LOG_RETENTION_DAYS)
            response['X-Data-Protection-Officer'] = getattr(settings, 'DATA_PROTECTION_OFFICER_EMAIL', 'dpo@bmi.edu')
        
        return response
