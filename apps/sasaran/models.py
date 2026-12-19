from django.db import models
from apps.core.models import TimeStampedModel


class Keluarga(TimeStampedModel):
    """
    Menyimpan data Kepala Keluarga / Kartu Keluarga (KK) di wilayah Posyandu.
    Satu keluarga bisa memiliki beberapa balita atau ibu hamil.
    """
    no_kk = models.CharField(max_length=20, unique=True, verbose_name="Nomor KK")
    nama_kepala_keluarga = models.CharField(max_length=150, verbose_name="Nama Kepala Keluarga")
    nama_ibu = models.CharField(max_length=150, verbose_name="Nama Ibu")
    no_hp = models.CharField(max_length=20, blank=True, verbose_name="No. HP / WA")
    rt_rw = models.CharField(max_length=20, blank=True, verbose_name="RT / RW")
    alamat = models.TextField(blank=True, verbose_name="Alamat")

    class Meta:
        verbose_name = "Keluarga (KK)"
        verbose_name_plural = "Daftar Keluarga (KK)"
        ordering = ["nama_kepala_keluarga"]

    def __str__(self):
        return f"{self.no_kk} - {self.nama_kepala_keluarga}"


class Balita(TimeStampedModel):
    """
    Data sasaran utama Posyandu (anak usia 0-59 bulan).
    """
    class JenisKelamin(models.TextChoices):
        LAKI_LAKI = "L", "Laki-laki"
        PEREMPUAN = "P", "Perempuan"

    class StatusAktif(models.TextChoices):
        AKTIF = "AKTIF", "Aktif"
        LULUS_5TH = "LULUS_5TH", "Lulus (> 5 Tahun)"
        PINDAH = "PINDAH", "Pindah Domisili"
        MENINGGAL = "MENINGGAL", "Meninggal"

    keluarga = models.ForeignKey(
        Keluarga,
        on_delete=models.CASCADE,
        related_name="daftar_balita",
        verbose_name="Keluarga (KK)",
    )
    nik = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        verbose_name="NIK Balita",
    )
    nama_lengkap = models.CharField(max_length=150, verbose_name="Nama Lengkap")
    jenis_kelamin = models.CharField(
        max_length=1,
        choices=JenisKelamin.choices,
        verbose_name="Jenis Kelamin",
    )
    tanggal_lahir = models.DateField(verbose_name="Tanggal Lahir")
    berat_lahir_kg = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Berat Lahir (kg)",
    )
    panjang_lahir_cm = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Panjang Lahir (cm)",
    )
    memiliki_kms = models.BooleanField(default=True, verbose_name="Memiliki Buku KIA / KMS")
    status_aktif = models.CharField(
        max_length=15,
        choices=StatusAktif.choices,
        default=StatusAktif.AKTIF,
        verbose_name="Status",
    )

    class Meta:
        verbose_name = "Balita"
        verbose_name_plural = "Daftar Balita"
        ordering = ["nama_lengkap"]

    def __str__(self):
        return f"{self.nama_lengkap} ({self.get_jenis_kelamin_display()})"


class IbuHamil(TimeStampedModel):
    """
    Data sasaran Ibu Hamil di wilayah Posyandu.
    """
    class StatusRisiko(models.TextChoices):
        NORMAL = "NORMAL", "Normal"
        RISTI = "RISTI", "Risiko Tinggi (Risti)"

    class StatusAktif(models.TextChoices):
        HAMIL = "HAMIL", "Sedang Hamil"
        MELAHIRKAN = "MELAHIRKAN", "Sudah Melahirkan"
        SELESAI = "SELESAI", "Selesai / Pindah"

    keluarga = models.ForeignKey(
        Keluarga,
        on_delete=models.CASCADE,
        related_name="daftar_ibu_hamil",
        verbose_name="Keluarga (KK)",
    )
    nik = models.CharField(max_length=20, unique=True, null=True, blank=True, verbose_name="NIK Ibu")
    nama_lengkap = models.CharField(max_length=150, verbose_name="Nama Lengkap")
    tanggal_lahir = models.DateField(null=True, blank=True, verbose_name="Tanggal Lahir")
    hpht = models.DateField(null=True, blank=True, verbose_name="HPHT (Hari Pertama Haid Terakhir)")
    status_risiko = models.CharField(
        max_length=10,
        choices=StatusRisiko.choices,
        default=StatusRisiko.NORMAL,
        verbose_name="Status Risiko",
    )
    status_aktif = models.CharField(
        max_length=15,
        choices=StatusAktif.choices,
        default=StatusAktif.HAMIL,
        verbose_name="Status",
    )

    class Meta:
        verbose_name = "Ibu Hamil"
        verbose_name_plural = "Daftar Ibu Hamil"
        ordering = ["nama_lengkap"]

    def __str__(self):
        return f"{self.nama_lengkap} ({self.get_status_risiko_display()})"