from django.shortcuts import render

from rest_framework import viewsets
from .models import Balita, IbuHamil, Keluarga
from .serializers import BalitaSerializer, IbuHamilSerializer, KeluargaSerializer


class KeluargaViewSet(viewsets.ModelViewSet):
    """CRUD lengkap untuk data Keluarga (KK)."""
    queryset = Keluarga.objects.all()
    serializer_class = KeluargaSerializer
    filterset_fields = ["rt_rw"]
    search_fields = ["no_kk", "nama_kepala_keluarga", "nama_ibu"]
    ordering_fields = ["nama_kepala_keluarga", "created_at"]


class BalitaViewSet(viewsets.ModelViewSet):
    """CRUD lengkap untuk data Balita."""
    queryset = Balita.objects.select_related("keluarga").all()
    serializer_class = BalitaSerializer
    filterset_fields = ["jenis_kelamin", "memiliki_kms", "status_aktif", "keluarga"]
    search_fields = ["nama_lengkap", "nik", "keluarga__nama_ibu", "keluarga__no_kk"]
    ordering_fields = ["nama_lengkap", "tanggal_lahir", "created_at"]


class IbuHamilViewSet(viewsets.ModelViewSet):
    """CRUD lengkap untuk data Ibu Hamil."""
    queryset = IbuHamil.objects.select_related("keluarga").all()
    serializer_class = IbuHamilSerializer
    filterset_fields = ["status_risiko", "status_aktif", "keluarga"]
    search_fields = ["nama_lengkap", "nik", "keluarga__no_kk"]
    ordering_fields = ["nama_lengkap", "hpht", "created_at"]