from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import (
    AbstractUser,
    UserManager,
)
from django.db import models


def user_profile_picture_path(
    instance,
    filename,
):
    return (
        f"profile_pictures/"
        f"user_{instance.id}/"
        f"{filename}"
    )


class ActiveAccountManager(UserManager):

    def get_queryset(self):
        return super().get_queryset().filter(
            is_active=True
        )


class Account(AbstractUser):

    profile_picture = models.ImageField(
        upload_to=user_profile_picture_path,
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.username


class ActiveAccount(Account):

    objects = ActiveAccountManager()

    class Meta:
        proxy = True
        verbose_name = "Active Account"
        verbose_name_plural = "Active Accounts"