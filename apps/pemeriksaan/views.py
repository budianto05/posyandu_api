from rest_framework import viewsets
from .models import PemberianLayanan, PemeriksaanBalita, PemeriksaanBumil
from .serializers import (
    PemberianLayananSerializer,
    PemeriksaanBalitaSerializer,
    PemeriksaanBumilSerializer,
)


class PemeriksaanBalitaViewSet(viewsets.ModelViewSet):
    queryset = (
        PemeriksaanBalita.objects.select_related("jadwal", "balita", "dicatat_oleh")
        .prefetch_related("layanan_diberikan__jenis_layanan")
        .all()
    )
    serializer_class = PemeriksaanBalitaSerializer
    filterset_fields = ["jadwal", "balita", "status_ntob"]
    search_fields = ["balita__nama_lengkap", "balita__nik"]
    ordering_fields = ["jadwal__tanggal", "usia_bulan", "berat_badan_kg"]

    def perform_create(self, serializer):
        serializer.save(dicatat_oleh=self.request.user)


class PemberianLayananViewSet(viewsets.ModelViewSet):
    queryset = PemberianLayanan.objects.select_related(
        "pemeriksaan_balita__balita", "jenis_layanan"
    ).all()
    serializer_class = PemberianLayananSerializer
    filterset_fields = ["pemeriksaan_balita", "jenis_layanan"]


class PemeriksaanBumilViewSet(viewsets.ModelViewSet):
    queryset = PemeriksaanBumil.objects.select_related(
        "jadwal", "ibu_hamil", "dicatat_oleh"
    ).all()
    serializer_class = PemeriksaanBumilSerializer
    filterset_fields = ["jadwal", "ibu_hamil", "diberi_ttd"]
    search_fields = ["ibu_hamil__nama_lengkap", "ibu_hamil__nik"]
    ordering_fields = ["jadwal__tanggal", "berat_badan_kg"]

    def perform_create(self, serializer):
        serializer.save(dicatat_oleh=self.request.user)
