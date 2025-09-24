from django.core.management.base import BaseCommand
from members.models import Member
import random

class Command(BaseCommand):
    help = "Seed the database with random members (students, staff, other)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--count",
            type=int,
            default=20,
            help="Number of members to create"
        )

    def handle(self, *args, **options):
        first_names = ["Aarav", "Vihaan", "Kabir", "Ananya", "Ishita", "Rohan", "Saanvi", "Arjun", "Meera", "Dev"]
        last_names = ["Sharma", "Patel", "Reddy", "Gupta", "Mehta", "Nair", "Iyer", "Khan", "Das", "Chopra"]

        roles = ["STUDENT", "STAFF", "OTHER"]

        count = options["count"]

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

        self.stdout.write(self.style.SUCCESS(f"✅ {count} Members created successfully"))
