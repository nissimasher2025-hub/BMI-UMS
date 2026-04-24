from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BookViewSet,
    BorrowRecordViewSet,
    BookReservationViewSet,
    LibrarySettingsView,
    StudentLibrarySummaryView,
)

router = DefaultRouter()
router.register(r'books', BookViewSet, basename='books')
router.register(r'borrows', BorrowRecordViewSet, basename='borrows')
router.register(r'reservations', BookReservationViewSet, basename='reservations')

urlpatterns = [
    path('', include(router.urls)),
    path('settings/', LibrarySettingsView.as_view(), name='library-settings'),
    path('summary/', StudentLibrarySummaryView.as_view(), name='library-summary'),
]
