from django.apps import AppConfig


class CoreConfig(AppConfig):
    # Tipe ID otomatis 64-bit integer untuk semua tabel di app core
    default_auto_field = "django.db.models.BigAutoField"
    # Path lengkap aplikasi sesuai struktur folder apps/core
    name = "apps.core"
    verbose_name = "Inti & Profil Posyandu"