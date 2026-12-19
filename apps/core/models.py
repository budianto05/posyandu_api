from django.db import models


class TimeStampedModel(models.Model):
    """
    Model dasar abstrak untuk dipakai ulang oleh semua tabel.
    Tujuannya menghindari duplikasi kolom waktu pembuatan & perubahan data.
    """
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Dibuat pada")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Diperbarui pada")

    class Meta:
        abstract = True  # Tidak dibuatkan tabel sendiri di database


class ProfilPosyandu(TimeStampedModel):
    """
    Menyimpan identitas resmi instansi Posyandu untuk kop surat & laporan.
    """
    nama_posyandu = models.CharField(max_length=150, verbose_name="Nama Posyandu")
    dusun = models.CharField(max_length=100, verbose_name="Dusun")
    desa = models.CharField(max_length=100, verbose_name="Desa")
    kecamatan = models.CharField(max_length=100, verbose_name="Kecamatan")
    kabupaten = models.CharField(max_length=100, verbose_name="Kabupaten")
    alamat_lengkap = models.TextField(blank=True, verbose_name="Alamat Lengkap")

    class Meta:
        verbose_name = "Profil Posyandu"
        verbose_name_plural = "Profil Posyandu"

    def __str__(self):
        return f"{self.nama_posyandu} - {self.dusun}"