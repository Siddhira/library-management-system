from django.urls import path
from . import views

app_name = "books"

urlpatterns = [
    # 📚 Book CRUD
    path("", views.BookListView.as_view(), name="book_list"),
    path("<int:pk>/", views.BookDetailView.as_view(), name="book_detail"),
    path("add/", views.BookCreateView.as_view(), name="book_add"),
    path("<int:pk>/edit/", views.BookUpdateView.as_view(), name="book_edit"),
    path("<int:pk>/delete/", views.BookDeleteView.as_view(), name="book_delete"),

    # 🔄 Borrow & Return
    path("<int:book_id>/borrow/", views.borrow_book, name="borrow_book"),
    path("<int:book_id>/return/", views.return_book, name="return_book"),
]
