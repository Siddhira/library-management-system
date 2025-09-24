from django.db import models
from django.utils import timezone
from books.models import Book
from members.models import Member


class Transaction(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    borrow_date = models.DateTimeField(default=timezone.now)
    due_date = models.DateTimeField(null=True, blank=True)
    return_date = models.DateTimeField(null=True, blank=True)

    def is_overdue(self):
        return self.return_date is None and timezone.now() > self.due_date

    def fine_amount(self):
        if self.is_overdue():
            days_overdue = (timezone.now() - self.due_date).days
            return days_overdue * 10  # fine = ₹10 per day
        return 0

    def save(self, *args, **kwargs):
        if not self.pk and not self.return_date:
            # Borrowing: reduce available copies
            if self.book.copies_available > 0:
                self.book.copies_available -= 1
                self.book.save()
        elif self.return_date:
            #  Returning: increase available copies
            self.book.copies_available += 1
            # Ensure we don’t exceed total copies
            if self.book.copies_available > self.book.copies_total:
                self.book.copies_available = self.book.copies_total
            self.book.save()

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.book.title} borrowed by {self.member.first_name} {self.member.last_name}"


class Fine(models.Model):
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=6, decimal_places=2)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Fine for {self.transaction.book.title} - ₹{self.amount}"
