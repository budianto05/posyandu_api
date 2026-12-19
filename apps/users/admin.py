from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Menampilkan kolom tambahan di tabel daftar pengguna
    list_display = ("username", "nama_lengkap", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active")

    # Menambahkan field kustom ke form edit user
    fieldsets = UserAdmin.fieldsets + (
        ("Informasi Posyandu", {"fields": ("nama_lengkap", "role")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informasi Posyandu", {"fields": ("nama_lengkap", "role")}),
    )