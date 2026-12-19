from django.contrib import admin
from .models import PemberianLayanan, PemeriksaanBalita, PemeriksaanBumil


class PemberianLayananInline(admin.TabularInline):
    model = PemberianLayanan
    extra = 1


@admin.register(PemeriksaanBalita)
class PemeriksaanBalitaAdmin(admin.ModelAdmin):
    list_display = (
        "balita",
        "jadwal",
        "usia_bulan",
        "berat_badan_kg",
        "tinggi_badan_cm",
        "status_ntob",
    )
    list_filter = ("jadwal", "status_ntob")
    search_fields = ("balita__nama_lengkap", "balita__nik")
    inlines = [PemberianLayananInline]


@admin.register(PemeriksaanBumil)
class PemeriksaanBumilAdmin(admin.ModelAdmin):
    list_display = ("ibu_hamil", "jadwal", "berat_badan_kg", "tekanan_darah", "diberi_ttd")
    list_filter = ("jadwal", "diberi_ttd")
    search_fields = ("ibu_hamil__nama_lengkap", "ibu_hamil__nik")
