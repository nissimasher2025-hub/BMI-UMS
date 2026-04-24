from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    FeeStructureViewSet,
    StudentFeeViewSet,
    PaymentViewSet,
    InvoiceViewSet,
    StudentFeeSummaryView,
)

router = DefaultRouter()
router.register(r'structures', FeeStructureViewSet, basename='fee-structures')
router.register(r'student-fees', StudentFeeViewSet, basename='student-fees')
router.register(r'payments', PaymentViewSet, basename='payments')
router.register(r'invoices', InvoiceViewSet, basename='invoices')

urlpatterns = [
    path('', include(router.urls)),
    path('summary/', StudentFeeSummaryView.as_view(), name='fee_summary'),
]
