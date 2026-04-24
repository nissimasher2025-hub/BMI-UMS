from django.db import models
from django.conf import settings


class Book(models.Model):
    """Library books catalog."""
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('borrowed', 'Borrowed'),
        ('reserved', 'Reserved'),
        ('maintenance', 'Under Maintenance'),
        ('lost', 'Lost'),
    ]
    
    CATEGORY_CHOICES = [
        ('textbook', 'Textbook'),
        ('reference', 'Reference Book'),
        ('journal', 'Journal/Magazine'),
        ('ebook', 'E-Book'),
        ('thesis', 'Thesis/Dissertation'),
        ('novel', 'Fiction/Novel'),
        ('other', 'Other'),
    ]
    
    title = models.CharField(max_length=300)
    author = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True, blank=True)
    publisher = models.CharField(max_length=200, blank=True)
    publication_year = models.PositiveIntegerField(null=True, blank=True)
    
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    subject = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    
    location = models.CharField(max_length=100, blank=True, help_text='Shelf/Rack location')
    cover_image = models.ImageField(upload_to='library/covers/', blank=True)
    digital_copy = models.FileField(upload_to='library/digital/', blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Book'
        verbose_name_plural = 'Books'
        ordering = ['title']
    
    def __str__(self):
        return f"{self.title} by {self.author}"
    
    def save(self, *args, **kwargs):
        # Update available copies if not set
        if not self.pk and self.available_copies == 1 and self.total_copies > 1:
            self.available_copies = self.total_copies
        super().save(*args, **kwargs)


class BorrowRecord(models.Model):
    """Book borrowing records."""
    
    STATUS_CHOICES = [
        ('requested', 'Requested'),
        ('approved', 'Approved'),
        ('borrowed', 'Borrowed'),
        ('returned', 'Returned'),
        ('overdue', 'Overdue'),
        ('renewed', 'Renewed'),
    ]
    
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='borrow_records'
    )
    borrower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='borrowed_books'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')
    
    # Dates
    requested_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    borrowed_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    
    # Tracking
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_borrows'
    )
    
    # Renewals
    renewal_count = models.PositiveIntegerField(default=0)
    max_renewals = models.PositiveIntegerField(default=2)
    
    # Fines
    fine_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fine_paid = models.BooleanField(default=False)
    
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Borrow Record'
        verbose_name_plural = 'Borrow Records'
        ordering = ['-requested_at']
    
    def __str__(self):
        return f"{self.book.title} - {self.borrower.username} ({self.status})"
    
    def approve(self, approved_by_user):
        """Approve borrow request."""
        from django.utils import timezone
        from datetime import timedelta
        
        self.status = 'approved'
        self.approved_at = timezone.now()
        self.approved_by = approved_by_user
        self.save()
    
    def mark_borrowed(self):
        """Mark book as borrowed."""
        from django.utils import timezone
        from datetime import timedelta
        
        self.status = 'borrowed'
        self.borrowed_at = timezone.now()
        # Set due date to 14 days from now
        self.due_date = timezone.now().date() + timedelta(days=14)
        
        # Decrease available copies
        self.book.available_copies -= 1
        if self.book.available_copies == 0:
            self.book.status = 'borrowed'
        self.book.save()
        
        self.save()
    
    def mark_returned(self):
        """Mark book as returned."""
        from django.utils import timezone
        
        self.status = 'returned'
        self.returned_at = timezone.now()
        
        # Increase available copies
        self.book.available_copies += 1
        self.book.status = 'available'
        self.book.save()
        
        self.save()
    
    def check_overdue(self):
        """Check if book is overdue."""
        from datetime import date
        if self.due_date and date.today() > self.due_date and self.status == 'borrowed':
            self.status = 'overdue'
            # Calculate fine: $1 per day overdue
            days_overdue = (date.today() - self.due_date).days
            self.fine_amount = days_overdue * 1.00
            self.save()
        return self.status == 'overdue'


class BookReservation(models.Model):
    """Book reservations for when books are not available."""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('fulfilled', 'Fulfilled'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='reservations'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='book_reservations'
    )
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    reserved_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    fulfilled_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = 'Book Reservation'
        verbose_name_plural = 'Book Reservations'
        unique_together = ['book', 'user', 'status']
        ordering = ['reserved_at']
    
    def __str__(self):
        return f"{self.book.title} reserved by {self.user.username}"


class LibrarySettings(models.Model):
    """Library configuration settings."""
    
    borrow_limit_days = models.PositiveIntegerField(default=14)
    max_books_per_user = models.PositiveIntegerField(default=5)
    fine_per_day = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    max_renewals = models.PositiveIntegerField(default=2)
    reservation_expiry_days = models.PositiveIntegerField(default=7)
    
    class Meta:
        verbose_name = 'Library Settings'
        verbose_name_plural = 'Library Settings'
    
    def __str__(self):
        return f"Library Settings (Borrow: {self.borrow_limit_days} days)"
