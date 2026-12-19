from rest_framework import serializers
from .models import JadwalPosyandu, JenisLayanan


class JadwalPosyanduSerializer(serializers.ModelSerializer):
    """Serializer untuk jadwal pelaksanaan bulanan Posyandu."""

    class Meta:
        model = JadwalPosyandu
        fields = [
            "id",
            "tanggal",
            "bulan",
            "tahun",
            "keterangan",
            "is_closed",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class JenisLayananSerializer(serializers.ModelSerializer):
    """Serializer untuk master daftar layanan (Imunisasi, Vitamin, dll)."""
    kategori_label = serializers.CharField(source="get_kategori_display", read_only=True)

    class Meta:
        model = JenisLayanan
        fields = [
            "id",
            "kode",
            "nama",
            "kategori",
            "kategori_label",
            "keterangan",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]