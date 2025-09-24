from django.contrib import admin
from .models import Book, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "isbn", "publisher", "year", "category", "copies_total", "copies_available")
    list_filter = ("category", "year")
    search_fields = ("title", "author", "isbn")
