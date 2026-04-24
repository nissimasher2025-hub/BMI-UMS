from rest_framework import serializers
from .models import Book, BorrowRecord, BookReservation, LibrarySettings


class BookSerializer(serializers.ModelSerializer):
    """Serializer for books."""
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'isbn', 'publisher', 'publication_year',
            'category', 'category_display', 'subject', 'description',
            'total_copies', 'available_copies', 'status', 'status_display',
            'location', 'cover_image', 'digital_copy', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BorrowRecordSerializer(serializers.ModelSerializer):
    """Serializer for borrow records."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    book_details = BookSerializer(source='book', read_only=True)
    borrower_name = serializers.CharField(source='borrower.get_full_name', read_only=True)
    approved_by_name = serializers.CharField(source='approved_by.get_full_name', read_only=True)
    is_overdue = serializers.SerializerMethodField()
    
    class Meta:
        model = BorrowRecord
        fields = [
            'id', 'book', 'book_details', 'borrower', 'borrower_name',
            'status', 'status_display', 'requested_at', 'approved_at',
            'borrowed_at', 'due_date', 'returned_at', 'approved_by',
            'approved_by_name', 'renewal_count', 'max_renewals',
            'fine_amount', 'fine_paid', 'notes', 'is_overdue'
        ]
        read_only_fields = [
            'id', 'requested_at', 'approved_at', 'borrowed_at',
            'returned_at', 'renewal_count'
        ]
    
    def get_is_overdue(self, obj):
        from datetime import date
        if obj.due_date and date.today() > obj.due_date:
            return obj.status == 'borrowed'
        return False


class BorrowRecordCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating borrow requests."""
    
    class Meta:
        model = BorrowRecord
        fields = ['book']
    
    def validate(self, data):
        user = self.context['request'].user
        book = data['book']
        
        # Check if book is available
        if book.available_copies < 1:
            raise serializers.ValidationError("Book is not available for borrowing")
        
        # Check if user already has an active borrow for this book
        existing = BorrowRecord.objects.filter(
            book=book,
            borrower=user,
            status__in=['requested', 'approved', 'borrowed']
        ).exists()
        
        if existing:
            raise serializers.ValidationError("You already have an active borrow request for this book")
        
        # Check borrow limit
        active_borrows = BorrowRecord.objects.filter(
            borrower=user,
            status__in=['borrowed', 'approved']
        ).count()
        
        if active_borrows >= 5:  # Max 5 books
            raise serializers.ValidationError("You have reached the maximum borrow limit (5 books)")
        
        return data
    
    def create(self, validated_data):
        validated_data['borrower'] = self.context['request'].user
        return super().create(validated_data)


class BookReservationSerializer(serializers.ModelSerializer):
    """Serializer for book reservations."""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    book_details = BookSerializer(source='book', read_only=True)
    
    class Meta:
        model = BookReservation
        fields = [
            'id', 'book', 'book_details', 'status', 'status_display',
            'reserved_at', 'expires_at', 'fulfilled_at'
        ]
        read_only_fields = ['id', 'reserved_at', 'expires_at', 'fulfilled_at']


class LibrarySettingsSerializer(serializers.ModelSerializer):
    """Serializer for library settings."""
    
    class Meta:
        model = LibrarySettings
        fields = [
            'id', 'borrow_limit_days', 'max_books_per_user',
            'fine_per_day', 'max_renewals', 'reservation_expiry_days'
        ]
