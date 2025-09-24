from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib import messages
from django.db.models import Count, Sum, F, Q
from django.http import HttpResponse
import csv
from django.contrib.admin.views.decorators import staff_member_required
from .models import Transaction
from books.models import Book
from members.models import Member
from django.contrib.auth.decorators import login_required
from .forms import BorrowForm


def home(request):
    return render(request, "library/home.html")


@staff_member_required
def all_transactions(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "all").strip()
    page = request.GET.get("page", "1").strip()

    queryset = Transaction.objects.select_related("member", "book").all().order_by("-borrow_date")

    if q:
        queryset = queryset.filter(
            Q(member__first_name__icontains=q)
            | Q(member__last_name__icontains=q)
            | Q(book__title__icontains=q)
            | Q(book__author__icontains=q)
        )

    if status == "active":
        queryset = queryset.filter(return_date__isnull=True)
    elif status == "returned":
        queryset = queryset.filter(return_date__isnull=False)
    elif status == "overdue":
        queryset = queryset.filter(return_date__isnull=True, due_date__lt=timezone.now())

    # Pagination
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    paginator = Paginator(queryset, 10)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {
        "page_obj": page_obj,
        "q": q,
        "status": status,
    }
    return render(request, "library/all_transactions.html", context)


@staff_member_required
def borrow_book(request, book_id, member_id):
    book = get_object_or_404(Book, id=book_id)
    member = get_object_or_404(Member, id=member_id)

    if book.copies_available > 0:
        # create transaction (Transaction.save will decrement copies)
        due_date = timezone.now() + timezone.timedelta(days=14)
        Transaction.objects.create(book=book, member=member, due_date=due_date)

        messages.success(request, f"✅ {book.title} borrowed successfully by {member.first_name}!")
    else:
        messages.error(request, f"❌ {book.title} is not available right now.")

    return redirect("library:all_transactions")


@staff_member_required
def borrow(request):
    if request.method == "POST":
        form = BorrowForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            book = transaction.book

            if book.copies_available > 0:
                transaction.due_date = timezone.now() + timezone.timedelta(days=14)
                transaction.save()  # Transaction.save will decrement copies

                messages.success(request, f"✅ {transaction.book.title} borrowed successfully!")
            else:
                messages.error(request, f"❌ {book.title} is not available right now.")

            return redirect("library:all_transactions")
    else:
        form = BorrowForm()
    
    return render(request, "library/borrow_form.html", {"form": form})


@staff_member_required
def return_book(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id)
    book = transaction.book

    if not transaction.return_date:
        transaction.return_date = timezone.now()
        transaction.save()  # Transaction.save will increment copies safely

        messages.success(request, f"📚 {book.title} has been returned successfully!")
    else:
        messages.warning(
            request,
            f"⚠️ {book.title} was already returned on {transaction.return_date.strftime('%d %b %Y')}."
        )

    return redirect("library:all_transactions")


@staff_member_required
def overdue_books(request):
    overdue = [t for t in Transaction.objects.all() if t.is_overdue()]
    return render(request, "library/overdue_books.html", {"overdue": overdue})


@staff_member_required
def fines(request):
    fines = [(t, t.fine_amount()) for t in Transaction.objects.all() if t.fine_amount() > 0]
    return render(request, "library/fines.html", {"fines": fines})


@staff_member_required
def mark_fine_paid(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id)
    # Create or update Fine record
    from .models import Fine
    fine, _ = Fine.objects.get_or_create(transaction=transaction, defaults={
        'amount': transaction.fine_amount(),
        'paid': True,
    })
    if not fine.paid:
        fine.paid = True
        fine.amount = transaction.fine_amount()
        fine.save()
    messages.success(request, "✅ Fine marked as paid.")
    return redirect('library:fines')


@staff_member_required
def admin_dashboard(request):
    total_books = Book.objects.aggregate(total=Sum("copies_total"))['total'] or 0
    available_books = Book.objects.aggregate(total=Sum("copies_available"))['total'] or 0
    total_members = Member.objects.count()
    total_transactions = Transaction.objects.count()
    active_loans = Transaction.objects.filter(return_date__isnull=True).count()
    overdue_count = sum(1 for t in Transaction.objects.all() if t.is_overdue())

    context = {
        "total_books": total_books,
        "available_books": available_books,
        "total_members": total_members,
        "total_transactions": total_transactions,
        "active_loans": active_loans,
        "overdue_count": overdue_count,
    }
    return render(request, "library/dashboard.html", context)


@staff_member_required
def export_transactions_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="transactions.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Member First Name', 'Member Last Name', 'Member Email',
        'Book Title', 'Book Author', 'ISBN',
        'Borrow Date', 'Due Date', 'Return Date', 'Overdue', 'Fine Amount'
    ])

    for t in Transaction.objects.select_related('member', 'book').all():
        writer.writerow([
            t.member.first_name,
            t.member.last_name,
            t.member.email,
            t.book.title,
            t.book.author,
            t.book.isbn,
            t.borrow_date.strftime('%Y-%m-%d %H:%M') if t.borrow_date else '',
            t.due_date.strftime('%Y-%m-%d %H:%M') if t.due_date else '',
            t.return_date.strftime('%Y-%m-%d %H:%M') if t.return_date else '',
            'Yes' if t.is_overdue() else 'No',
            f"{t.fine_amount():.2f}"
        ])

    return response
