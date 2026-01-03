from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from .managers import UserManager
from simple_history.models import HistoricalRecords


class User(AbstractBaseUser, PermissionsMixin):

    history = HistoricalRecords()
    ROLE_CHOICES = [
        ("candidate", "Соискатель"),
        ("employer", "Работодатель"),
        ("admin", "Администратор"),
    ]

    email = models.EmailField(unique=True, verbose_name="Почта")
    full_name = models.CharField(max_length=200, verbose_name="Полное имя")
    avatar_image = models.ImageField(
        upload_to="users/avatars/", blank=True, null=True, verbose_name="Фото"
    )

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="candidate")

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.email
