from django.shortcuts import render

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import JadwalPosyandu, JenisLayanan
from .serializers import JadwalPosyanduSerializer, JenisLayananSerializer


class JadwalPosyanduViewSet(viewsets.ModelViewSet):
    """CRUD lengkap untuk jadwal Posyandu bulanan."""
    queryset = JadwalPosyandu.objects.all()
    serializer_class = JadwalPosyanduSerializer
    filterset_fields = ["bulan", "tahun", "is_closed"]
    search_fields = ["keterangan"]
    ordering_fields = ["tanggal", "tahun", "bulan"]

    @action(detail=True, methods=["post"])
    def tutup(self, request, pk=None):
        """Mengunci jadwal Posyandu setelah laporan bulanan disahkan."""
        jadwal = self.get_object()
        if jadwal.is_closed:
            return Response(
                {"detail": "Jadwal bulan ini sudah dikunci sebelumnya."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        jadwal.is_closed = True
        jadwal.save(update_fields=["is_closed", "updated_at"])
        return Response(
            {"detail": f"Jadwal {jadwal.bulan:02d}/{jadwal.tahun} berhasil dikunci."},
            status=status.HTTP_200_OK,
        )


class JenisLayananViewSet(viewsets.ModelViewSet):
    """CRUD lengkap untuk master jenis layanan."""
    queryset = JenisLayanan.objects.all()
    serializer_class = JenisLayananSerializer
    filterset_fields = ["kategori"]
    search_fields = ["kode", "nama"]
    ordering_fields = ["kategori", "nama"]