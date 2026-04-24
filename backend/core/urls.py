from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    CustomTokenObtainPairView,
    UserRegistrationView,
    UserListView,
    UserDetailView,
    CurrentUserView,
    PasswordChangeView,
    StudentProfileListView,
    StudentProfileDetailView,
    FacultyProfileListView,
    FacultyProfileDetailView,
)
from .privacy_views import (
    DataExportView,
    AccountDeletionView,
    PrivacyPolicyView,
    CookieConsentView,
)
from .html_views import (
    PrivacyPolicyHTMLView,
    TermsOfServiceHTMLView,
    CookieConsentHTMLView,
    PrivacyDashboardHTMLView,
    PrivacyPolicyAPIView,
    TermsOfServiceAPIView,
)

urlpatterns = [
    # JWT Authentication
    path('login/', CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # User Registration
    path('register/', UserRegistrationView.as_view(), name='user_register'),
    
    # Current User
    path('me/', CurrentUserView.as_view(), name='current_user'),
    path('change-password/', PasswordChangeView.as_view(), name='change_password'),
    
    # User Management (Admin)
    path('users/', UserListView.as_view(), name='user_list'),
    path('users/<str:pk>/', UserDetailView.as_view(), name='user_detail'),
    
    # Student Profiles
    path('students/', StudentProfileListView.as_view(), name='student_list'),
    path('students/<str:student_id>/', StudentProfileDetailView.as_view(), name='student_detail'),
    
    # Faculty Profiles
    path('faculty/', FacultyProfileListView.as_view(), name='faculty_list'),
    path('faculty/<str:employee_id>/', FacultyProfileDetailView.as_view(), name='faculty_detail'),
    
    # Privacy & GDPR Compliance (API - JSON)
    path('privacy/export/', DataExportView.as_view(), name='data_export'),
    path('privacy/delete-account/', AccountDeletionView.as_view(), name='account_deletion'),
    path('privacy/policy/', PrivacyPolicyAPIView.as_view(), name='privacy_policy_api'),
    path('privacy/cookies/', CookieConsentView.as_view(), name='cookie_consent_api'),
    path('terms-of-service/', TermsOfServiceAPIView.as_view(), name='terms_of_service_api'),
    
    # Privacy Pages (HTML - Web)
    path('privacy-policy/', PrivacyPolicyHTMLView.as_view(), name='privacy_policy'),
    path('terms-of-service/', TermsOfServiceHTMLView.as_view(), name='terms_of_service'),
    path('cookie-consent/', CookieConsentHTMLView.as_view(), name='cookie_consent'),
    path('privacy-dashboard/', PrivacyDashboardHTMLView.as_view(), name='privacy_dashboard'),
]
