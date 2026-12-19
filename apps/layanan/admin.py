import csv
import io
import zipfile

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone

from apps.pemeriksaan.models import PemeriksaanBalita
from .models import JadwalPosyandu, JenisLayanan

CSV_HEADERS = [
    "No KK",
    "NIK Balita",
    "Nama Balita",
    "Jenis Kelamin",
    "Tanggal Periksa",
    "Usia (Bulan)",
    "Berat Badan (kg)",
    "Tinggi Badan (cm)",
    "Lingkar Kepala (cm)",
    "LiLA (cm)",
    "Status N/T/O/B",
    "Catatan Kader",
]


def _build_csv_bytes_for_jadwal(jadwal: JadwalPosyandu) -> bytes:
    qs = (
        PemeriksaanBalita.objects.filter(jadwal=jadwal)
        .select_related("balita", "balita__keluarga")
        .order_by("balita__nama_lengkap")
    )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(CSV_HEADERS)

    for p in qs:
        balita = p.balita
        keluarga = getattr(balita, "keluarga", None)
        tgl_periksa = (
            getattr(p, "tanggal_periksa", None)
            or getattr(p, "tanggal", None)
            or jadwal.tanggal
        )
        writer.writerow([
            getattr(keluarga, "no_kk", ""),
            getattr(balita, "nik", ""),
            getattr(balita, "nama_lengkap", ""),
            getattr(balita, "jenis_kelamin", ""),
            tgl_periksa,
            p.usia_bulan,
            f"{p.berat_badan_kg:.2f}" if p.berat_badan_kg is not None else "",
            f"{p.tinggi_badan_cm:.2f}" if p.tinggi_badan_cm is not None else "",
            f"{p.lingkar_kepala_cm:.2f}" if p.lingkar_kepala_cm is not None else "",
            f"{p.lila_cm:.2f}" if p.lila_cm is not None else "",
            p.status_ntob,
            p.catatan_kader or "",
        ])

    return buffer.getvalue().encode("utf-8-sig")


@admin.action(description="Export CSV/ZIP pemeriksaan balita (jadwal terpilih)")
def export_pemeriksaan_balita_csv(modeladmin, request, queryset):
    jadwals = list(queryset.order_by("tahun", "bulan", "pk"))
    if not jadwals:
        return

    if len(jadwals) == 1:
        jadwal = jadwals[0]
        filename = f"pemeriksaan_balita_{jadwal.tahun}_{int(jadwal.bulan):02d}.csv"
        response = HttpResponse(
            _build_csv_bytes_for_jadwal(jadwal),
            content_type="text/csv; charset=utf-8",
        )
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    zip_buffer = io.BytesIO()
    used_names = set()
    with zipfile.ZipFile(zip_buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for jadwal in jadwals:
            base_name = f"pemeriksaan_balita_{jadwal.tahun}_{int(jadwal.bulan):02d}.csv"
            entry_name = base_name
            if entry_name in used_names:
                entry_name = f"pemeriksaan_balita_{jadwal.tahun}_{int(jadwal.bulan):02d}_id{jadwal.pk}.csv"
            used_names.add(entry_name)
            zf.writestr(entry_name, _build_csv_bytes_for_jadwal(jadwal))

    stamp = timezone.localdate().strftime("%Y%m%d")
    zip_filename = f"rekap_pemeriksaan_balita_{stamp}.zip"
    response = HttpResponse(zip_buffer.getvalue(), content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="{zip_filename}"'
    return response


@admin.register(JadwalPosyandu)
class JadwalPosyanduAdmin(admin.ModelAdmin):
    list_display = ("bulan", "tahun", "tanggal", "is_closed")
    list_filter = ("tahun", "is_closed")
    actions = [export_pemeriksaan_balita_csv]


@admin.register(JenisLayanan)
class JenisLayananAdmin(admin.ModelAdmin):
    list_display = ("nama", "kategori")