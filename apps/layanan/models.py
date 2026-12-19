from django.db import models
from apps.core.models import TimeStampedModel


class JadwalPosyandu(TimeStampedModel):
    """
    Mencatat jadwal pelaksanaan Posyandu setiap bulan.
    Menjadi acuan utama saat mencatat pemeriksaan balita/ibu hamil.
    """
    tanggal = models.DateField(verbose_name="Tanggal Pelaksanaan")
    bulan = models.PositiveSmallIntegerField(verbose_name="Bulan (1-12)")
    tahun = models.PositiveSmallIntegerField(verbose_name="Tahun")
    keterangan = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Keterangan",
        help_text="Contoh: Posyandu Rutin Bulan Desember",
    )
    is_closed = models.BooleanField(
        default=False,
        verbose_name="Tutup Buku / Terkunci",
        help_text="Jika aktif, laporan bulan ini sudah disahkan dan data tidak bisa diubah sembarangan.",
    )

    class Meta:
        verbose_name = "Jadwal Posyandu"
        verbose_name_plural = "Daftar Jadwal Posyandu"
        ordering = ["-tahun", "-bulan", "-tanggal"]
        constraints = [
            models.UniqueConstraint(
                fields=["bulan", "tahun"],
                name="unique_jadwal_per_bulan_tahun",
            )
        ]

    def __str__(self):
        return f"Posyandu {self.bulan:02d}/{self.tahun} ({self.tanggal})"


class JenisLayanan(TimeStampedModel):
    """
    Master data jenis layanan kesehatan di Posyandu:
    Imunisasi, Vitamin, Obat Cacing, TTD, atau PMT.
    """
    class Kategori(models.TextChoices):
        IMUNISASI = "IMUNISASI", "Imunisasi"
        VITAMIN = "VITAMIN", "Vitamin"
        OBAT_CACING = "OBAT_CACING", "Obat Cacing"
        TTD = "TTD", "Tablet Tambah Darah (TTD)"
        PMT = "PMT", "Pemberian Makanan Tambahan (PMT)"

    kode = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="Kode Layanan",
        help_text="Contoh: BCG, POLIO-1, VIT-A-BIRU",
    )
    nama = models.CharField(max_length=150, verbose_name="Nama Layanan")
    kategori = models.CharField(
        max_length=20,
        choices=Kategori.choices,
        verbose_name="Kategori",
    )
    keterangan = models.TextField(blank=True, verbose_name="Keterangan / Dosis")

    class Meta:
        verbose_name = "Jenis Layanan"
        verbose_name_plural = "Daftar Jenis Layanan"
        ordering = ["kategori", "nama"]

    def __str__(self):
        return f"[{self.get_kategori_display()}] {self.nama}"