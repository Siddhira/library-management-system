import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone

from books.models import Book
from members.models import Member
from library.models import Transaction, Fine


class Command(BaseCommand):
    help = "Seed the database with members and transactions"

    def add_arguments(self, parser):
        parser.add_argument("--members", type=int, default=0, help="Number of members to create")
        parser.add_argument("--transactions", type=int, default=0, help="Number of transactions to create")

    def handle(self, *args, **options):
        members_count = options["members"]
        transactions_count = options["transactions"]

        # ✅ Seed Members
        if members_count > 0:
            self.stdout.write(self.style.SUCCESS(f"Creating {members_count} members..."))
            for i in range(members_count):
                Member.objects.create(
                    first_name=f"First{i}",
                    last_name=f"Last{i}",
                    email=f"user{i}@example.com",
                    phone=f"99999{i:05d}",
                    membership_type=random.choice(["STUDENT", "STAFF", "OTHER"]),
                )
            self.stdout.write(self.style.SUCCESS("✅ Members created successfully!"))

        # ✅ Seed Transactions
        if transactions_count > 0:
            books = list(Book.objects.all())
            members = list(Member.objects.all())

            if not books or not members:
                self.stdout.write(self.style.ERROR("❌ No books or members found! Please seed them first."))
                return

            self.stdout.write(self.style.SUCCESS(f"Creating {transactions_count} transactions..."))
            for i in range(transactions_count):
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
                    return_date=return_date
                )

                if t.is_overdue():
                    Fine.objects.create(transaction=t, amount=t.fine_amount(), paid=False)

            self.stdout.write(self.style.SUCCESS("✅ Transactions created successfully!"))
