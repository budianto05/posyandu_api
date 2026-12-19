import csv
from datetime import datetime

from django.http import HttpResponse
from django.views.generic import TemplateView
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.pemeriksaan.models import PemeriksaanBalita
from apps.sasaran.models import Balita
from .services import hitung_rekap_skdn
from django.contrib.auth.mixins import LoginRequiredMixin
 
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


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


 

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "posyandu/dashboard.html"
    login_url = "/login/"
    redirect_field_name = "next"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        balita_qs = Balita.objects.all()
        pemeriksaan_qs = PemeriksaanBalita.objects.all()

        total_s = balita_qs.count()
        total_k = balita_qs.filter(memiliki_kms=True).count()
        total_d = pemeriksaan_qs.values("balita_id").distinct().count()
        total_n = pemeriksaan_qs.filter(status_ntob="N").count()

        context.update(
            {
                "skdn_s": total_s,
                "skdn_k": total_k,
                "skdn_d": total_d,
                "skdn_n": total_n,
            }
        )
        return context
    
    
 
class RekapSKDNPageView(LoginRequiredMixin, TemplateView):
    template_name = "laporan/rekap_skdn.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sekarang = datetime.now()
        periode = self.request.GET.get("periode", "").strip()

        tahun, bulan = sekarang.year, sekarang.month
        if periode:
            try:
                bagian = periode.split("-")
                if len(bagian) == 2:
                    tahun = int(bagian[0])
                    bulan = int(bagian[1])
            except ValueError:
                pass
        else:
            periode = f"{tahun}-{bulan:02d}"

        raw = hitung_rekap_skdn(bulan, tahun)
        s = raw.get("S", 0)
        k = raw.get("K", 0)
        d = raw.get("D", 0)
        n = raw.get("N", 0)

        persen_d_s = round((d / s) * 100, 1) if s else 0
        persen_n_d = round((n / d) * 100, 1) if d else 0

        context.update({
            "periode": periode,
            "skdn": {
                "s": s,
                "k": k,
                "d": d,
                "n": n,
                "persen_d_s": persen_d_s,
                "persen_n_d": persen_n_d,
            },
            "export_csv_url": f"/api/v1/laporan/export/balita.csv?bulan={bulan}&tahun={tahun}",
        })
        return context