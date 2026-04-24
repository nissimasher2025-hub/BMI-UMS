from rest_framework import generics, permissions, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import timedelta
from .models import Book, BorrowRecord, BookReservation, LibrarySettings
from .serializers import (
    BookSerializer,
    BorrowRecordSerializer,
    BorrowRecordCreateSerializer,
    BookReservationSerializer,
    LibrarySettingsSerializer,
)


class BookViewSet(ModelViewSet):
    """ViewSet for managing books."""
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'subject', 'status', 'publication_year']
    search_fields = ['title', 'author', 'isbn', 'description']
    ordering_fields = ['title', 'author', 'publication_year', 'created_at']
    ordering = ['title']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]


class BorrowRecordViewSet(ModelViewSet):
    """ViewSet for managing borrow records."""
    queryset = BorrowRecord.objects.all()
    serializer_class = BorrowRecordSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BorrowRecordCreateSerializer
        return BorrowRecordSerializer
    
    def get_permissions(self):
        if self.action in ['approve', 'mark_returned', 'mark_borrowed']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        
        # Users see their own borrow records
        if user.is_student or user.is_faculty:
            return BorrowRecord.objects.filter(borrower=user)
        
        # Library staff and admin see all
        if user.is_library or user.is_admin:
            return BorrowRecord.objects.all()
        
        return BorrowRecord.objects.filter(borrower=user)
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def approve(self, request, pk=None):
        """Approve a borrow request."""
        borrow = self.get_object()
        borrow.approve(request.user)
        return Response(
            {'message': 'Borrow request approved', 'status': borrow.status},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def mark_borrowed(self, request, pk=None):
        """Mark book as borrowed."""
        borrow = self.get_object()
        borrow.mark_borrowed()
        return Response(
            {'message': 'Book marked as borrowed', 'due_date': borrow.due_date},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def mark_returned(self, request, pk=None):
        """Mark book as returned."""
        borrow = self.get_object()
        borrow.mark_returned()
        return Response(
            {'message': 'Book marked as returned'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'])
    def renew(self, request, pk=None):
        """Renew a borrowed book."""
        borrow = self.get_object()
        
        # Check if user owns this borrow
        if borrow.borrower != request.user:
            return Response(
                {'error': 'You can only renew your own borrows'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        if borrow.status != 'borrowed':
            return Response(
                {'error': 'Can only renew borrowed books'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if borrow.renewal_count >= borrow.max_renewals:
            return Response(
                {'error': f'Maximum renewals ({borrow.max_renewals}) reached'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Extend due date
        borrow.due_date = borrow.due_date + timedelta(days=14)
        borrow.renewal_count += 1
        borrow.status = 'renewed'
        borrow.save()
        
        return Response(
            {
                'message': 'Book renewed successfully',
                'new_due_date': borrow.due_date,
                'renewals_remaining': borrow.max_renewals - borrow.renewal_count
            },
            status=status.HTTP_200_OK
        )


class BookReservationViewSet(ModelViewSet):
    """ViewSet for managing book reservations."""
    queryset = BookReservation.objects.all()
    serializer_class = BookReservationSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']
    
    def get_queryset(self):
        user = self.request.user
        
        # Users see their own reservations
        if user.is_student or user.is_faculty:
            return BookReservation.objects.filter(user=user)
        
        # Library staff and admin see all
        if user.is_library or user.is_admin:
            return BookReservation.objects.all()
        
        return BookReservation.objects.filter(user=user)
    
    def perform_create(self, serializer):
        # Set expiration date
        expires = timezone.now() + timedelta(days=7)
        serializer.save(user=self.request.user, expires_at=expires)


class LibrarySettingsView(APIView):
    """Get or update library settings."""
    permission_classes = [permissions.IsAdminUser]
    
    def get(self, request):
        settings = LibrarySettings.objects.first()
        if not settings:
            settings = LibrarySettings.objects.create()
        serializer = LibrarySettingsSerializer(settings)
        return Response(serializer.data)
    
    def put(self, request):
        settings = LibrarySettings.objects.first()
        if not settings:
            settings = LibrarySettings.objects.create()
        
        serializer = LibrarySettingsSerializer(settings, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StudentLibrarySummaryView(APIView):
    """Get student's library summary."""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        user = request.user
        
        # Check overdue
        for borrow in BorrowRecord.objects.filter(borrower=user, status='borrowed'):
            borrow.check_overdue()
        
        active_borrows = BorrowRecord.objects.filter(
            borrower=user,
            status__in=['borrowed', 'renewed']
        ).count()
        
        overdue_count = BorrowRecord.objects.filter(
            borrower=user,
            status='overdue'
        ).count()
        
        pending_fines = sum(
            b.fine_amount for b in BorrowRecord.objects.filter(
                borrower=user,
                fine_paid=False
            )
        )
        
        recent_borrows = BorrowRecord.objects.filter(
            borrower=user
        ).order_by('-requested_at')[:5]
        
        return Response({
            'active_borrows': active_borrows,
            'overdue_count': overdue_count,
            'pending_fines': pending_fines,
            'recent_borrows': BorrowRecordSerializer(recent_borrows, many=True).data,
            'max_books': 5,
            'books_remaining': 5 - active_borrows,
        })
