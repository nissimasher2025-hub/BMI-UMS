"""
BMI University Management System - Django Settings
"""

import os
from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-dev-key-change-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
]

LOCAL_APPS = [
    'core',
    'admissions',
    'students',
    'finance',
    'courses_exams',
    'library',
    'transcripts',
    'attendance',
    'analytics',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'core.middleware.SecurityHeadersMiddleware',  # GDPR/ISO 27001 compliance
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.CookieConsentMiddleware',  # GDPR cookie tracking
    'core.middleware.AuditLogMiddleware',  # Compliance audit logging
    'core.middleware.DataRetentionMiddleware',  # Data retention headers
]

ROOT_URLCONF = 'bmi_ums.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'bmi_ums.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('DB_NAME', 'bmi_ums'),
        'USER': os.getenv('DB_USER', 'bmiuser'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'bmipass123'),
        'HOST': os.getenv('DB_HOST', 'db'),
        'PORT': os.getenv('DB_PORT', '5432'),
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Custom User Model
AUTH_USER_MODEL = 'core.CustomUser'

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ],
}

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=int(os.getenv('JWT_ACCESS_TOKEN_LIFETIME_MINUTES', '60'))),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.getenv('JWT_REFRESH_TOKEN_LIFETIME_DAYS', '7'))),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

# CORS Settings
CORS_ALLOWED_ORIGINS = os.getenv(
    'CORS_ALLOWED_ORIGINS',
    'http://localhost:5173,http://127.0.0.1:5173'
).split(',')

# Email Settings
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', '587'))
EMAIL_USE_TLS = os.getenv('EMAIL_USE_TLS', 'True').lower() == 'true'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER', '')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD', '')

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
}

# =============================================================================
# DOCUMENT SECURITY CONFIGURATION
# =============================================================================

# University Information for Documents
UNIVERSITY_NAME = os.getenv('UNIVERSITY_NAME', 'BMI University')
UNIVERSITY_ADDRESS = os.getenv('UNIVERSITY_ADDRESS', 'BMI University Campus, Main Road, City, Country')
UNIVERSITY_WEBSITE = os.getenv('UNIVERSITY_WEBSITE', 'https://bmi.edu')
UNIVERSITY_LOGO_PATH = os.getenv('UNIVERSITY_LOGO_PATH', 'static/images/university_logo.png')
VERIFICATION_BASE_URL = os.getenv('VERIFICATION_BASE_URL', 'https://verify.bmi.edu')

# Logo Configuration (for bright/dark backgrounds)
# - Dark background logo: Use for digital displays, dark themed documents
# - Light background logo: Use for printed documents, watermarks, light themed documents
# Provided URLs:
# - BMI-PNG.png: Primary logo for light backgrounds (dark colored)
# - bitmap.png: Watermark/subtle logo (light colored for dark backgrounds)
UNIVERSITY_LOGO_DARK_URL = os.getenv('UNIVERSITY_LOGO_DARK_URL', 'https://i.ibb.co/Gv2vPdJC/BMI-PNG.png')  # For light backgrounds (documents)
UNIVERSITY_LOGO_LIGHT_URL = os.getenv('UNIVERSITY_LOGO_LIGHT_URL', 'https://i.ibb.co/QvwkRdwW/bitmap.png')  # For dark backgrounds (watermarks)
# Alternative: Use local static files
# UNIVERSITY_LOGO_DARK_URL = '/static/images/logo_dark.png'
# UNIVERSITY_LOGO_LIGHT_URL = '/static/images/logo_light.png'

# Document Signing Configuration
DOCUMENT_SIGNING_ENABLED = os.getenv('DOCUMENT_SIGNING_ENABLED', 'True').lower() == 'true'
SIGNATURE_KEY_PATH = os.getenv('SIGNATURE_KEY_PATH', BASE_DIR / 'security' / 'signing_key.pem')
SIGNATURE_CERT_PATH = os.getenv('SIGNATURE_CERT_PATH', BASE_DIR / 'security' / 'signing_cert.pem')
SIGNATURE_KEY_PASSWORD = os.getenv('SIGNATURE_KEY_PASSWORD', '')

# QR Code Configuration
QR_CODE_ENABLED = os.getenv('QR_CODE_ENABLED', 'True').lower() == 'true'
QR_CODE_VERSION = int(os.getenv('QR_CODE_VERSION', '10'))  # 1-40, higher = more capacity
QR_CODE_ERROR_CORRECTION = os.getenv('QR_CODE_ERROR_CORRECTION', 'H')  # L, M, Q, H
QR_CODE_BOX_SIZE = int(os.getenv('QR_CODE_BOX_SIZE', '6'))
QR_CODE_BORDER = int(os.getenv('QR_CODE_BORDER', '2'))

# Security Watermark Configuration
WATERMARK_ENABLED = os.getenv('WATERMARK_ENABLED', 'True').lower() == 'true'
WATERMARK_OPACITY = float(os.getenv('WATERMARK_OPACITY', '0.08'))  # 0.0 - 1.0
WATERMARK_TEXT = os.getenv('WATERMARK_TEXT', 'OFFICIAL DOCUMENT')

# Guilloche Pattern Configuration
GUILLOCHE_ENABLED = os.getenv('GUILLOCHE_ENABLED', 'True').lower() == 'true'
GUILLOCHE_SEED = os.getenv('GUILLOCHE_SEED', 'bmi_university_2024')

# Microtext Configuration
MICROTEXT_ENABLED = os.getenv('MICROTEXT_ENABLED', 'True').lower() == 'true'
MICROTEXT_CONTENT = os.getenv('MICROTEXT_CONTENT', 'BMI UNIVERSITY OFFICIAL DOCUMENT VERIFIED')

# Document Verification
VERIFICATION_RATE_LIMIT = int(os.getenv('VERIFICATION_RATE_LIMIT', '100'))  # requests per hour per IP
VERIFICATION_CACHE_TTL = int(os.getenv('VERIFICATION_CACHE_TTL', '3600'))  # seconds

# PKI Configuration
PKI_ROOT_CA_PATH = os.getenv('PKI_ROOT_CA_PATH', BASE_DIR / 'security' / 'root_ca.pem')
PKI_INTERMEDIATE_CA_PATH = os.getenv('PKI_INTERMEDIATE_CA_PATH', BASE_DIR / 'security' / 'intermediate_ca.pem')
PKI_CERT_VALIDITY_YEARS = int(os.getenv('PKI_CERT_VALIDITY_YEARS', '5'))

# Document Hash Algorithm
DOCUMENT_HASH_ALGORITHM = os.getenv('DOCUMENT_HASH_ALGORITHM', 'sha256')  # sha256, sha384, sha512

# Security Feature Flags
SECURITY_FEATURES = {
    'digital_signature': DOCUMENT_SIGNING_ENABLED,
    'qr_code_verification': QR_CODE_ENABLED,
    'visual_watermark': WATERMARK_ENABLED,
    'guilloche_pattern': GUILLOCHE_ENABLED,
    'microtext': MICROTEXT_ENABLED,
    'anti_copy_pattern': True,
    'document_fingerprint': True,
}

# =============================================================================
# SECURITY & PRIVACY HEADERS (GDPR, ISO 27001 Compliance)
# =============================================================================

# Security Headers
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_SSL_REDIRECT = os.getenv('SECURE_SSL_REDIRECT', 'False').lower() == 'true'

# Cookie Security
SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
CSRF_COOKIE_SECURE = os.getenv('CSRF_COOKIE_SECURE', 'False').lower() == 'true'
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True

# Data Retention Settings
AUDIT_LOG_RETENTION_DAYS = int(os.getenv('AUDIT_LOG_RETENTION_DAYS', '2555'))  # 7 years
SESSION_DATA_RETENTION_DAYS = int(os.getenv('SESSION_DATA_RETENTION_DAYS', '30'))
FAILED_LOGIN_RETENTION_DAYS = int(os.getenv('FAILED_LOGIN_RETENTION_DAYS', '365'))

# Privacy Settings
DATA_PROTECTION_OFFICER_EMAIL = os.getenv('DATA_PROTECTION_OFFICER_EMAIL', 'dpo@bmi.edu')
PRIVACY_POLICY_URL = os.getenv('PRIVACY_POLICY_URL', 'https://bmi.edu/privacy-policy')
TERMS_OF_SERVICE_URL = os.getenv('TERMS_OF_SERVICE_URL', 'https://bmi.edu/terms-of-service')

# Rate Limiting (Additional to DRF throttling)
LOGIN_ATTEMPT_LIMIT = 5  # per minute
PASSWORD_RESET_LIMIT = 3  # per hour

# Celery Configuration
CELERY_BROKER_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'UTC'

# Stripe Configuration
STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY', '')
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', '')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

# Frontend URL for emails
FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://localhost:5173')
DEFAULT_FROM_EMAIL = os.getenv('DEFAULT_FROM_EMAIL', 'noreply@bmi.edu')
