from django.contrib import admin
from .models import Transaction, Fine

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("member", "book", "borrow_date", "due_date", "return_date", "is_overdue_display")
    list_filter = ("borrow_date", "due_date", "return_date")

    def is_overdue_display(self, obj):
        return obj.is_overdue()
    is_overdue_display.boolean = True
    is_overdue_display.short_description = "Overdue?"

@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = ("transaction", "amount", "paid")
    list_filter = ("paid",)
