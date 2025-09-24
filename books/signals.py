# books/signals.py
from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Book
import requests

@receiver(pre_save, sender=Book)
def fetch_book_cover(sender, instance, **kwargs):
    """
    Fetch cover from Open Library if not provided.
    Example: https://covers.openlibrary.org/b/isbn/9780140328721-L.jpg
    """
    if instance.isbn and not instance.cover:
        try:
            url = f"https://covers.openlibrary.org/b/isbn/{instance.isbn}-L.jpg"
            response = requests.get(url)
            if response.status_code == 200:
                instance.cover = url
            else:
                # fallback image from static
                instance.cover = "/static/img/libraryBooks.jpg"
        except Exception:
            instance.cover = "/static/img/libraryBooks.jpg"
