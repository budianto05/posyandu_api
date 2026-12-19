from datetime import date
from decimal import Decimal
from .models import PemeriksaanBalita


def hitung_usia_bulan(tanggal_lahir: date, tanggal_periksa: date) -> int:
    """Menghitung usia balita dalam satuan bulan penuh pada saat ditimbang."""
    if tanggal_periksa < tanggal_lahir:
        return 0

    usia = (tanggal_periksa.year - tanggal_lahir.year) * 12 + (
        tanggal_periksa.month - tanggal_lahir.month
    )
    if tanggal_periksa.day < tanggal_lahir.day:
        usia -= 1
    return max(usia, 0)


def tentukan_status_ntob(balita, jadwal, berat_badan_kg: Decimal) -> str:
    """Menentukan status N/T/O/B berdasarkan pemeriksaan sebelumnya."""
    pemeriksaan_sebelumnya = (
        PemeriksaanBalita.objects.select_related("jadwal")
        .filter(balita=balita, jadwal__tanggal__lt=jadwal.tanggal)
        .order_by("-jadwal__tanggal")
        .first()
    )

    if not pemeriksaan_sebelumnya:
        return PemeriksaanBalita.StatusNTOB.BARU

    if jadwal.bulan == 1:
        bulan_lalu, tahun_lalu = 12, jadwal.tahun - 1
    else:
        bulan_lalu, tahun_lalu = jadwal.bulan - 1, jadwal.tahun

    if (
        pemeriksaan_sebelumnya.jadwal.bulan != bulan_lalu
        or pemeriksaan_sebelumnya.jadwal.tahun != tahun_lalu
    ):
        return PemeriksaanBalita.StatusNTOB.ABSEN

    if berat_badan_kg > pemeriksaan_sebelumnya.berat_badan_kg:
        return PemeriksaanBalita.StatusNTOB.NAIK
    return PemeriksaanBalita.StatusNTOB.TETAP
