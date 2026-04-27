from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FeeStructureViewSet,
    StudentFeeViewSet,
    PaymentViewSet,
    InvoiceViewSet,
    StudentFeeSummaryView,
)
from .stripe_views import (
    CreatePaymentIntentView,
    ConfirmPaymentView,
    PaymentHistoryView,
    stripe_webhook,
    StripeConfigView,
)

router = DefaultRouter()
router.register(r'structures', FeeStructureViewSet, basename='fee-structures')
router.register(r'student-fees', StudentFeeViewSet, basename='student-fees')
router.register(r'payments', PaymentViewSet, basename='payments')
router.register(r'invoices', InvoiceViewSet, basename='invoices')

urlpatterns = [
    path('', include(router.urls)),
    path('summary/', StudentFeeSummaryView.as_view(), name='fee_summary'),
    path('stripe/create-intent/', CreatePaymentIntentView.as_view(), name='stripe-create-intent'),
    path('stripe/confirm/', ConfirmPaymentView.as_view(), name='stripe-confirm'),
    path('stripe/history/', PaymentHistoryView.as_view(), name='stripe-history'),
    path('stripe/config/', StripeConfigView.as_view(), name='stripe-config'),
    path('stripe/webhook/', stripe_webhook, name='stripe-webhook'),
]
