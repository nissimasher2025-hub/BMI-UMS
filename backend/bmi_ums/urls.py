"""
BMI UMS URL Configuration
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.html_views import (
    PrivacyPolicyHTMLView,
    TermsOfServiceHTMLView,
    CookieConsentHTMLView,
    PrivacyDashboardHTMLView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('core.urls')),
    path('api/admissions/', include('admissions.urls')),
    path('api/students/', include('students.urls')),
    path('api/finance/', include('finance.urls')),
    path('api/courses/', include('courses_exams.urls')),
    path('api/library/', include('library.urls')),
    path('api/transcripts/', include('transcripts.urls')),
    path('api/attendance/', include('attendance.urls')),
    path('api/analytics/', include('analytics.urls')),
    
    # Privacy & Compliance Pages (HTML - accessible without /api/ prefix)
    path('privacy-policy/', PrivacyPolicyHTMLView.as_view(), name='privacy_policy'),
    path('terms-of-service/', TermsOfServiceHTMLView.as_view(), name='terms_of_service'),
    path('cookie-consent/', CookieConsentHTMLView.as_view(), name='cookie_consent'),
    path('privacy-dashboard/', PrivacyDashboardHTMLView.as_view(), name='privacy_dashboard'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
