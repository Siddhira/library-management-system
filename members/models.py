from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User


class Member(models.Model):
    MEMBERSHIP_CHOICES = [
        ('STUDENT', 'Student'),
        ('STAFF', 'Staff'),
        ('OTHER', 'Other'),
    ]

    
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="member_profile",
        null=True,   
        blank=True
    )

    # Extra profile info
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    membership_type = models.CharField(
        max_length=20,
        choices=MEMBERSHIP_CHOICES
       
    )
    
    joined_at = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
