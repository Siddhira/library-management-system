from django.db import migrations
import random


def seed_books(apps, schema_editor):
    Category = apps.get_model("books", "Category")
    Book = apps.get_model("books", "Book")

    # Categories list
    categories = [
        "Science", "Technology", "Engineering", "Mathematics",
        "History", "Geography", "Story", "Novel",
        "Philosophy", "Arts"
    ]

    category_objs = []
    for name in categories:
        cat, _ = Category.objects.get_or_create(name=name)
        category_objs.append(cat)

    # Clear old books
    Book.objects.all().delete()

    # Insert 50 books
    for i in range(1, 51):
        category = random.choice(category_objs)
        total_copies = random.randint(2, 8)
        available = random.randint(0, total_copies)

        Book.objects.create(
            title=f"Sample Book {i}",
            author=f"Author {i}",
            isbn=f"9783161484{i:03d}",  # unique ISBN
            publisher="OpenAI Press",
            year=random.randint(1990, 2024),
            cover=f"https://picsum.photos/seed/book{i}/200/300",
            copies_total=total_copies,
            copies_available=available,
            category=category,
        )


def unseed_books(apps, schema_editor):
    Book = apps.get_model("books", "Book")
    Book.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("books", "0005_alter_category_options"),  # ✅ adjust if needed
    ]

    operations = [
        migrations.RunPython(seed_books, reverse_code=unseed_books),
    ]
