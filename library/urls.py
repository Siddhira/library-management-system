from django.urls import path
from . import views

app_name = "library"

urlpatterns = [
    path("", views.home, name="home"),
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("transactions/", views.all_transactions, name="all_transactions"),
    path("transactions/export/csv/", views.export_transactions_csv, name="export_transactions_csv"),
    path("transactions/borrow/<int:book_id>/<int:member_id>/", views.borrow_book, name="borrow_book"),
    path("transactions/return/<int:transaction_id>/", views.return_book, name="return_book"),  # 🔥 new
    path("transactions/overdue/", views.overdue_books, name="overdue_books"),
    path("borrow/", views.borrow, name="borrow"),
    path("transactions/fines/", views.fines, name="fines"),
    path("transactions/fines/<int:transaction_id>/paid/", views.mark_fine_paid, name="mark_fine_paid"),
]
