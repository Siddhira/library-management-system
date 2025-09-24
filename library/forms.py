from django import forms
from books.models import Book
from members.models import Member
from .models import Transaction
from django.utils import timezone
from datetime import timedelta


class BorrowForm(forms.ModelForm):
    member = forms.ModelChoiceField(
        queryset=Member.objects.all(),
        label="Select Member"
    )
    book = forms.ModelChoiceField(
        queryset=Book.objects.filter(copies_available__gt=0),
        label="Select Book"
    )

    class Meta:
        model = Transaction
        fields = ["member", "book"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs.update({"class": "form-select form-select-lg border-0 shadow-sm"})
            else:
                field.widget.attrs.update({"class": "form-control form-control-lg border-0 shadow-sm"})

    def save(self, commit=True):
        transaction = super().save(commit=False)
        transaction.borrow_date = timezone.now()
        transaction.due_date = timezone.now() + timedelta(days=14)
        if commit:
            # Let Transaction.save manage stock updates safely
            transaction.save()
        return transaction
