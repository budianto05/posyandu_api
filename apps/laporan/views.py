import csv
from datetime import datetime
from django.http import HttpResponse
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.pemeriksaan.models import PemeriksaanBalita
from .services import hitung_rekap_skdn


def _parse_bulan_tahun(request):
    sekarang = datetime.now()
    try:
        bulan = int(request.query_params.get("bulan", sekarang.month))
        tahun = int(request.query_params.get("tahun", sekarang.year))
    except ValueError:
        return None, None, "Parameter bulan dan tahun harus berupa angka."

    if not (1 <= bulan <= 12):
        return None, None, "Parameter bulan harus antara 1 sampai 12."
    if not (2000 <= tahun <= 2100):
        return None, None, "Parameter tahun tidak valid."
    return bulan, tahun, None


class RekapSKDNView(APIView):
    """Mengambil rekapitulasi SKDN bulanan Posyandu."""

    @extend_schema(
        parameters=[
            OpenApiParameter("bulan", OpenApiTypes.INT, required=False, description="Bulan (1-12)"),
            OpenApiParameter("tahun", OpenApiTypes.INT, required=False, description="Tahun (misal: 2026)"),
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        bulan, tahun, error = _parse_bulan_tahun(request)
        if error:
            return Response({"detail": error}, status=status.HTTP_400_BAD_REQUEST)
        data = hitung_rekap_skdn(bulan, tahun)
        return Response(data, status=status.HTTP_200_OK)


class ExportPemeriksaanBalitaCSVView(APIView):
    """Mengunduh data pemeriksaan balita bulanan dalam format CSV."""

    @extend_schema(
        parameters=[
            OpenApiParameter("bulan", OpenApiTypes.INT, required=False, description="Bulan (1-12)"),
            OpenApiParameter("tahun", OpenApiTypes.INT, required=False, description="Tahun (misal: 2026)"),
        ],
        responses={(200, "text/csv"): OpenApiTypes.BINARY},
    )
    def get(self, request):
        bulan, tahun, error = _parse_bulan_tahun(request)
        if error:
            return Response({"detail": error}, status=status.HTTP_400_BAD_REQUEST)

        qs = (
            PemeriksaanBalita.objects.select_related("jadwal", "balita__keluarga")
            .filter(jadwal__bulan=bulan, jadwal__tahun=tahun)
            .order_by("balita__nama_lengkap")
        )

        filename = f"pemeriksaan_balita_{tahun}_{bulan:02d}.csv"
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        response.write("\ufeff")  # BOM agar Excel/LibreOffice membaca UTF-8 dengan rapi

        writer = csv.writer(response)
        writer.writerow([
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
        ])

        for item in qs:
            writer.writerow([
                item.balita.keluarga.no_kk,
                item.balita.nik,
                item.balita.nama_lengkap,
                item.balita.jenis_kelamin,
                item.jadwal.tanggal.isoformat(),
                item.usia_bulan,
                item.berat_badan_kg,
                item.tinggi_badan_cm or "",
                item.lingkar_kepala_cm or "",
                item.lila_cm or "",
                item.status_ntob,
                item.catatan_kader,
            ])

        return response
