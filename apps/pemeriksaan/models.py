from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedModel
from apps.layanan.models import JadwalPosyandu, JenisLayanan
from apps.sasaran.models import Balita, IbuHamil


class PemeriksaanBalita(TimeStampedModel):
    """Mencatat hasil penimbangan & pengukuran balita setiap jadwal Posyandu."""

    class StatusNTOB(models.TextChoices):
        NAIK = "N", "N - Berat Badan Naik"
        TETAP = "T", "T - Berat Badan Tetap / Tidak Naik"
        ABSEN = "O", "O - Tidak Datang Bulan Lalu"
        BARU = "B", "B - Baru Pertama Kali Menimbang"

    jadwal = models.ForeignKey(
        JadwalPosyandu,
        on_delete=models.PROTECT,
        related_name="pemeriksaan_balita",
        verbose_name="Jadwal Posyandu",
    )
    balita = models.ForeignKey(
        Balita,
        on_delete=models.CASCADE,
        related_name="riwayat_pemeriksaan",
        verbose_name="Balita",
    )
    berat_badan_kg = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name="Berat Badan (kg)",
    )
    tinggi_badan_cm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Tinggi / Panjang Badan (cm)",
    )
    lingkar_kepala_cm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Lingkar Kepala (cm)",
    )
    lila_cm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="LiLA (cm)",
    )
    usia_bulan = models.PositiveSmallIntegerField(
        default=0,
        verbose_name="Usia saat Ditimbang (bulan)",
    )
    status_ntob = models.CharField(
        max_length=1,
        choices=StatusNTOB.choices,
        default=StatusNTOB.BARU,
        verbose_name="Status N/T/O/B",
    )
    catatan_kader = models.TextField(blank=True, verbose_name="Catatan Kader / Bidan")
    dicatat_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Dicatat Oleh",
    )

    class Meta:
        verbose_name = "Pemeriksaan Balita"
        verbose_name_plural = "Daftar Pemeriksaan Balita"
        ordering = ["-jadwal__tanggal", "balita__nama_lengkap"]
        constraints = [
            models.UniqueConstraint(
                fields=["jadwal", "balita"],
                name="unique_pemeriksaan_balita_per_jadwal",
            )
        ]

    def __str__(self):
        return f"{self.balita.nama_lengkap} - {self.jadwal}"


class PemberianLayanan(TimeStampedModel):
    """Mencatat layanan tambahan (Imunisasi, Vitamin, Obat Cacing, PMT)."""

    pemeriksaan_balita = models.ForeignKey(
        PemeriksaanBalita,
        on_delete=models.CASCADE,
        related_name="layanan_diberikan",
        verbose_name="Pemeriksaan Balita",
    )
    jenis_layanan = models.ForeignKey(
        JenisLayanan,
        on_delete=models.PROTECT,
        verbose_name="Jenis Layanan",
    )
    dosis_atau_keterangan = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Dosis / Keterangan",
    )

    class Meta:
        verbose_name = "Pemberian Layanan"
        verbose_name_plural = "Daftar Pemberian Layanan"

    def __str__(self):
        return f"{self.pemeriksaan_balita.balita.nama_lengkap} - {self.jenis_layanan.nama}"


class PemeriksaanBumil(TimeStampedModel):
    """Mencatat hasil pemeriksaan bulanan Ibu Hamil di Posyandu."""

    jadwal = models.ForeignKey(
        JadwalPosyandu,
        on_delete=models.PROTECT,
        related_name="pemeriksaan_bumil",
        verbose_name="Jadwal Posyandu",
    )
    ibu_hamil = models.ForeignKey(
        IbuHamil,
        on_delete=models.CASCADE,
        related_name="riwayat_pemeriksaan",
        verbose_name="Ibu Hamil",
    )
    berat_badan_kg = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        verbose_name="Berat Badan (kg)",
    )
    tekanan_darah = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Tekanan Darah",
    )
    lila_cm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="LiLA (cm)",
    )
    diberi_ttd = models.BooleanField(
        default=False,
        verbose_name="Diberi Tablet Tambah Darah (TTD)",
    )
    catatan_bidan = models.TextField(blank=True, verbose_name="Catatan Bidan")
    dicatat_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Dicatat Oleh",
    )

    class Meta:
        verbose_name = "Pemeriksaan Ibu Hamil"
        verbose_name_plural = "Daftar Pemeriksaan Ibu Hamil"
        ordering = ["-jadwal__tanggal", "ibu_hamil__nama_lengkap"]
        constraints = [
            models.UniqueConstraint(
                fields=["jadwal", "ibu_hamil"],
                name="unique_pemeriksaan_bumil_per_jadwal",
            )
        ]

    def __str__(self):
        return f"{self.ibu_hamil.nama_lengkap} - {self.jadwal}"
