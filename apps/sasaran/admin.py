from django.contrib import admin
from .models import Balita, IbuHamil, Keluarga


@admin.register(Keluarga)
class KeluargaAdmin(admin.ModelAdmin):
    list_display = ("no_kk", "nama_kepala_keluarga", "nama_ibu", "rt_rw", "no_hp")
    search_fields = ("no_kk", "nama_kepala_keluarga", "nama_ibu")


@admin.register(Balita)
class BalitaAdmin(admin.ModelAdmin):
    list_display = ("nama_lengkap", "nik", "jenis_kelamin", "tanggal_lahir", "memiliki_kms", "status_aktif")
    list_filter = ("jenis_kelamin", "memiliki_kms", "status_aktif")
    search_fields = ("nama_lengkap", "nik", "keluarga__nama_ibu")


@admin.register(IbuHamil)
class IbuHamilAdmin(admin.ModelAdmin):
    list_display = ("nama_lengkap", "nik", "hpht", "status_risiko", "status_aktif")
    list_filter = ("status_risiko", "status_aktif")
    search_fields = ("nama_lengkap", "nik", "keluarga__no_kk")