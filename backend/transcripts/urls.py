from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    TranscriptViewSet,
    CertificateViewSet,
    TranscriptRequestViewSet,
    StudentTranscriptsListView,
)
from .verification_views import (
    DocumentVerificationView,
    QRVerificationView,
    DocumentHashVerificationView,
    BulkVerificationView,
)

router = DefaultRouter()
router.register(r'transcripts', TranscriptViewSet, basename='transcripts')
router.register(r'certificates', CertificateViewSet, basename='certificates')
router.register(r'requests', TranscriptRequestViewSet, basename='transcript-requests')

urlpatterns = [
    path('', include(router.urls)),
    path('my-transcripts/', StudentTranscriptsListView.as_view(), name='my-transcripts'),
    
    # Public Verification Endpoints (No authentication required)
    path('verify/<uuid:document_uuid>/', DocumentVerificationView.as_view(), name='document-verify'),
    path('verify/qr/', QRVerificationView.as_view(), name='qr-verify'),
    path('verify/hash/', DocumentHashVerificationView.as_view(), name='hash-verify'),
    path('verify/bulk/', BulkVerificationView.as_view(), name='bulk-verify'),
]
