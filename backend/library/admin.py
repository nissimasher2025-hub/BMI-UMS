from django.contrib import admin
from .models import Book, BorrowRecord, BookReservation, LibrarySettings


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'isbn', 'category', 'available_copies', 'total_copies', 'status']
    list_filter = ['category', 'status', 'publication_year']
    search_fields = ['title', 'author', 'isbn', 'subject']


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ['book', 'borrower', 'status', 'due_date', 'fine_amount', 'requested_at']
    list_filter = ['status', 'due_date']
    search_fields = ['book__title', 'borrower__username']


@admin.register(BookReservation)
class BookReservationAdmin(admin.ModelAdmin):
    list_display = ['book', 'user', 'status', 'reserved_at', 'expires_at']
    list_filter = ['status']
    search_fields = ['book__title', 'user__username']


@admin.register(LibrarySettings)
class LibrarySettingsAdmin(admin.ModelAdmin):
    list_display = ['borrow_limit_days', 'max_books_per_user', 'fine_per_day']
