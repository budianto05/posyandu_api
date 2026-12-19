from django.db.models import Count, Q
from apps.layanan.models import JadwalPosyandu
from apps.pemeriksaan.models import PemeriksaanBalita
from apps.sasaran.models import Balita


def hitung_rekap_skdn(bulan: int, tahun: int) -> dict:
    """
    Menghitung rekapitulasi SKDN Posyandu untuk bulan & tahun tertentu:
    - S: Jumlah balita aktif terdaftar (sasaran)
    - K: Jumlah balita memiliki KMS
    - D: Jumlah balita yang ditimbang pada jadwal bulan tersebut
    - N: Jumlah balita dengan status berat badan naik (N)
    - Rincian T, O, B sebagai informasi tambahan
    """
    jadwal = JadwalPosyandu.objects.filter(bulan=bulan, tahun=tahun).first()

    sasaran_qs = Balita.objects.filter(status_aktif=Balita.StatusAktif.AKTIF)
    s_jumlah = sasaran_qs.count()
    k_jumlah = sasaran_qs.filter(memiliki_kms=True).count()

    if not jadwal:
        return {
            "bulan": bulan,
            "tahun": tahun,
            "jadwal_ditemukan": False,
            "is_closed": False,
            "S": s_jumlah,
            "K": k_jumlah,
            "D": 0,
            "N": 0,
            "rincian_status": {"N": 0, "T": 0, "O": 0, "B": 0},
            "persen_ds": 0.0,
            "persen_ns_d": 0.0,
        }

    agregat = PemeriksaanBalita.objects.filter(jadwal=jadwal).aggregate(
        d_jumlah=Count("id"),
        n_jumlah=Count("id", filter=Q(status_ntob=PemeriksaanBalita.StatusNTOB.NAIK)),
        t_jumlah=Count("id", filter=Q(status_ntob=PemeriksaanBalita.StatusNTOB.TETAP)),
        o_jumlah=Count("id", filter=Q(status_ntob=PemeriksaanBalita.StatusNTOB.ABSEN)),
        b_jumlah=Count("id", filter=Q(status_ntob=PemeriksaanBalita.StatusNTOB.BARU)),
    )

    d_jumlah = agregat["d_jumlah"] or 0
    n_jumlah = agregat["n_jumlah"] or 0

    persen_ds = round((d_jumlah / s_jumlah) * 100, 2) if s_jumlah else 0.0
    persen_ns_d = round((n_jumlah / d_jumlah) * 100, 2) if d_jumlah else 0.0

    return {
        "bulan": bulan,
        "tahun": tahun,
        "jadwal_ditemukan": True,
        "is_closed": jadwal.is_closed,
        "S": s_jumlah,
        "K": k_jumlah,
        "D": d_jumlah,
        "N": n_jumlah,
        "rincian_status": {
            "N": n_jumlah,
            "T": agregat["t_jumlah"] or 0,
            "O": agregat["o_jumlah"] or 0,
            "B": agregat["b_jumlah"] or 0,
        },
        "persen_ds": persen_ds,
        "persen_ns_d": persen_ns_d,
    }
