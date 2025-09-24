import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from books.models import Book
from members.models import Member
from library.models import Transaction, Fine


class Command(BaseCommand):
    help = "Seed members and transactions for the library"

    def add_arguments(self, parser):
        parser.add_argument("--members", type=int, default=20, help="Number of members to create")
        parser.add_argument("--transactions", type=int, default=20, help="Number of transactions to create")

    def handle(self, *args, **options):
        self.seed_members(options["members"])
        self.seed_transactions(options["transactions"])

    def seed_members(self, count):
        if Member.objects.exists():
            self.stdout.write(self.style.WARNING("⚠️ Members already exist, skipping."))
            return

        first_names = ["Aarav", "Vihaan", "Kabir", "Ananya", "Ishita", "Rohan", "Saanvi", "Arjun", "Meera", "Dev"]
        last_names = ["Sharma", "Patel", "Reddy", "Gupta", "Mehta", "Nair", "Iyer", "Khan", "Das", "Chopra"]
        roles = ["STUDENT", "STAFF", "OTHER"]

        for i in range(count):
            first = random.choice(first_names)
            last = random.choice(last_names)
            email = f"{first.lower()}.{last.lower()}{random.randint(1,999)}@example.com"
            role = random.choice(roles)

            Member.objects.create(
                first_name=first,
                last_name=last,
                email=email,
                phone=f"+91{random.randint(6000000000, 9999999999)}",
                membership_type=role
            )

        self.stdout.write(self.style.SUCCESS(f"✅ {count} Members created."))

    def seed_transactions(self, count):
        books = list(Book.objects.all())
        members = list(Member.objects.all())

        if not books or not members:
            self.stdout.write(self.style.ERROR("❌ Add books and members first!"))
            return

        for i in range(count):
            book = random.choice(books)
            member = random.choice(members)

            borrow_date = timezone.now() - timedelta(days=random.randint(1, 30))
            due_date = borrow_date + timedelta(days=14)
            return_date = borrow_date + timedelta(days=random.randint(1, 30)) if random.random() < 0.5 else None

            t = Transaction.objects.create(
                member=member,
                book=book,
                borrow_date=borrow_date,
                due_date=due_date,
                return_date=return_date,
            )

            if t.is_overdue():
                Fine.objects.create(transaction=t, amount=t.fine_amount(), paid=False)

        self.stdout.write(self.style.SUCCESS(f"✅ {count} Transactions created."))
