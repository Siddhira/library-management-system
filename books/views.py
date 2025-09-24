from django.views import generic
from django.urls import reverse_lazy
from django.db.models import Q, Sum, F
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required

from .models import Book, Category
from .forms import BookForm
from library.models import Transaction
from members.models import Member           

from django.views.generic import ListView
BORROW_LIMIT = 3
from .models import Book


class BookListView(ListView):
    model = Book
    template_name = "books/book_list.html"
    context_object_name = "books"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Available books (sum of copies_available)
        available_books = Book.objects.aggregate(
            available=Sum("copies_available")
        )["available"] or 0

        # Borrowed books (total - available)
        borrowed_books = Book.objects.aggregate(
            borrowed=Sum(F("copies_total") - F("copies_available"))
        )["borrowed"] or 0

        context.update({
            "total_available_books": available_books,
            "total_borrowed_books": borrowed_books,
        })
        return context
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        q = self.request.GET.get("q", "").strip()
        category = self.request.GET.get("category", "All").strip()

        # ✅ Group books by category → simple dict
        grouped_books = {}
        for book in self.get_queryset():
            grouped_books.setdefault(book.category, []).append(book)

        # 📊 Calculate new stats
        total_available_books = Book.objects.aggregate(total=Sum("copies_available"))["total"] or 0
        total_borrowed_books = Book.objects.aggregate(
            total=Sum(F("copies_total") - F("copies_available"))
        )["total"] or 0

        context.update({
            "q": q,
            "selected_category": category,
            "categories": Category.objects.all(),
            "grouped_books": grouped_books,

            # ✅ Replaced stats
            "total_available_books": total_available_books,
            "total_borrowed_books": total_borrowed_books,
        })
        return context

# 📖 Single book detail page
class BookDetailView(generic.DetailView):
    model = Book
    template_name = "books/book_detail.html"
    context_object_name = "book"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.get_object()
        context["borrowed_count"] = book.copies_total - book.copies_available

        # Compute borrow/return options for current user
        can_borrow = False
        can_return = False
        if self.request.user.is_authenticated:
            try:
                member = Member.objects.get(user=self.request.user)
                # User can return if they have an active (unreturned) transaction for this book
                has_active = Transaction.objects.filter(
                    book=book, member=member, return_date__isnull=True
                ).exists()
                can_return = has_active
                # User can borrow if copies are available and they have no active loan for this book
                can_borrow = (book.copies_available > 0) and (not has_active)
            except Member.DoesNotExist:
                can_borrow = False
                can_return = False

        context.update({
            "can_borrow": can_borrow,
            "can_return": can_return,
        })

        # Admin tools: members list and active transactions for this book
        if self.request.user.is_staff:
            context["all_members"] = Member.objects.all().order_by("first_name", "last_name")
            context["active_transactions"] = (
                Transaction.objects
                .filter(book=book, return_date__isnull=True)
                .select_related("member")
                .order_by("-borrow_date")
            )
        return context


# ➕ Add new book (requires login)
class BookCreateView(LoginRequiredMixin, generic.CreateView):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"
    success_url = reverse_lazy("books:book_list")

    def form_valid(self, form):
        messages.success(self.request, "✅ Book added successfully!")
        return super().form_valid(form)


# ✏️ Update existing book (requires login)
class BookUpdateView(LoginRequiredMixin, generic.UpdateView):
    model = Book
    form_class = BookForm
    template_name = "books/book_form.html"
    success_url = reverse_lazy("books:book_list")

    def form_valid(self, form):
        messages.success(self.request, "✅ Book updated successfully!")
        return super().form_valid(form)


# 🗑️ Delete a book (requires login)
class BookDeleteView(LoginRequiredMixin, generic.DeleteView):
    model = Book
    template_name = "books/book_confirm_delete.html"
    success_url = reverse_lazy("books:book_list")
    context_object_name = "book"

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "🗑️ Book deleted successfully!")
        return super().delete(request, *args, **kwargs)


# 📖 Borrow a book
@login_required
def borrow_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if book.copies_available <= 0:
        messages.error(request, "❌ This book is not available for borrowing.")
        return redirect("books:book_detail", pk=book.id)

    try:
        member = Member.objects.get(user=request.user)  # 🔑 Assumes Member links to User
    except Member.DoesNotExist:
        messages.error(request, "⚠️ You must be a registered member to borrow books.")
        return redirect("books:book_detail", pk=book.id)

    # Enforce per-member active borrow limit
    active_loans_count = Transaction.objects.filter(member=member, return_date__isnull=True).count()
    if active_loans_count >= BORROW_LIMIT:
        messages.error(request, f"⚠️ Borrow limit reached ({BORROW_LIMIT}). Return a book to borrow more.")
        return redirect("books:book_detail", pk=book.id)

    # Avoid duplicate active loan for same book
    if Transaction.objects.filter(book=book, member=member, return_date__isnull=True).exists():
        messages.warning(request, "You already have this book borrowed.")
        return redirect("books:book_detail", pk=book.id)

    # ✅ Create a new borrow transaction (Transaction.save will adjust copies)
    Transaction.objects.create(
        book=book,
        member=member,
        borrow_date=timezone.now(),
        due_date=timezone.now() + timezone.timedelta(days=14),
    )

    messages.success(request, f"📚 You successfully borrowed '{book.title}'.")
    return redirect("books:book_detail", pk=book.id)


# 🔄 Return a book
@login_required
def return_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    try:
        member = Member.objects.get(user=request.user)
    except Member.DoesNotExist:
        messages.error(request, "⚠️ You must be a registered member to return books.")
        return redirect("books:book_detail", pk=book.id)

    # ✅ Find the latest unreturned transaction
    transaction = (
        Transaction.objects
        .filter(book=book, member=member, return_date__isnull=True)
        .order_by("-borrow_date")
        .first()
    )

    if not transaction:
        messages.error(request, "⚠️ You have not borrowed this book or it is already returned.")
        return redirect("books:book_detail", pk=book.id)

    # ✅ Mark as returned
    transaction.return_date = timezone.now()
    transaction.save()  # Transaction.save will adjust copies back

    messages.success(request, f"✅ You successfully returned '{book.title}'.")
    return redirect("books:book_detail", pk=book.id)
