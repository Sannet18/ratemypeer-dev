from django.db import models
from django.contrib.auth.models import AbstractBaseUser
from django.utils import timezone

from .managers import UserManager

    # Keep your other fields below
class User(AbstractBaseUser):
    
    last_login = None
    

    ROLE_CHOICES = [
        ("user", "User"),
        ("moderator", "Moderator"),
    ]

    STATUS_CHOICES = [
        ("active", "Active"),
        ("banned", "Banned"),
    ]

    id = models.BigAutoField(primary_key=True)

    first_name = models.TextField()
    last_name = models.TextField()

    username = models.TextField(unique=True)
    email = models.TextField(unique=True)

    password = models.TextField(db_column="password_hash")

    role = models.TextField(
        choices=ROLE_CHOICES,
        default="user"
    )

    status = models.TextField(
        choices=STATUS_CHOICES,
        default="active"
    )

    ban_reason = models.TextField(null=True, blank=True)
    banned_at = models.DateTimeField(null=True, blank=True)

    profile_photo_url = models.TextField(null=True, blank=True)
    email_verified_at = models.DateTimeField(null=True, blank=True)

    terms_accepted_at = models.DateTimeField()

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email", "first_name", "last_name"]

    @property
    def is_active(self):
        return self.status == "active"

    class Meta:
        managed = False
        db_table = "users"

    def __str__(self):
        return self.username