from django.db import migrations

def create_default_categories(apps, schema_editor):
    Category = apps.get_model("books", "Category")
    default_categories = [
        "Story",
        "Science",
        "History",
        "Engineering",
        "Adventure",
        "Technology",
        "Literature",
        "Children Books",
    ]

    for name in default_categories:
        Category.objects.get_or_create(name=name)

def delete_default_categories(apps, schema_editor):
    Category = apps.get_model("books", "Category")
    Category.objects.filter(
        name__in=[
            "Story",
            "Science",
            "History",
            "Engineering",
            "Adventure",
            "Technology",
            "Literature",
            "Children Books",
        ]
    ).delete()

class Migration(migrations.Migration):

    dependencies = [
        ("books", "0001_initial"),  # replace with your last migration name
    ]

    operations = [
        migrations.RunPython(create_default_categories, delete_default_categories),
    ]
