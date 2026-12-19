from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    # Path lengkap aplikasi sesuai struktur folder apps/users
    name = "apps.users"
    verbose_name = "Manajemen Pengguna & Peran"