from django.contrib import admin
from .models import ProfilPosyandu


@admin.register(ProfilPosyandu)
class ProfilPosyanduAdmin(admin.ModelAdmin):
    list_display = ("nama_posyandu", "dusun", "desa", "kecamatan", "kabupaten")