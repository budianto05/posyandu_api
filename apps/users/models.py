from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Model pengguna kustom yang mewarisi AbstractUser bawaan Django.
    Login tetap menggunakan username + password, ditambah peran (role).
    """

    class Role(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        BIDAN = "BIDAN", "Bidan Desa"
        KADER = "KADER", "Kader Posyandu"
        VIEWER = "VIEWER", "Kepala Dusun / Viewer"

    nama_lengkap = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Nama Lengkap",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.KADER,
        verbose_name="Peran",
    )

    class Meta:
        verbose_name = "Pengguna"
        verbose_name_plural = "Daftar Pengguna"

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"