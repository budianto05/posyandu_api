from rest_framework import serializers
from .models import Balita, IbuHamil, Keluarga


class KeluargaSerializer(serializers.ModelSerializer):
    """Serializer untuk data Kartu Keluarga / Orang Tua."""

    class Meta:
        model = Keluarga
        fields = [
            "id",
            "no_kk",
            "nama_kepala_keluarga",
            "nama_ibu",
            "no_hp",
            "rt_rw",
            "alamat",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class BalitaSerializer(serializers.ModelSerializer):
    """Serializer untuk data sasaran Balita."""
    # Field tambahan read-only agar frontend langsung dapat info singkat keluarga
    nama_ibu = serializers.CharField(source="keluarga.nama_ibu", read_only=True)
    no_kk = serializers.CharField(source="keluarga.no_kk", read_only=True)

    class Meta:
        model = Balita
        fields = [
            "id",
            "keluarga",
            "no_kk",
            "nama_ibu",
            "nik",
            "nama_lengkap",
            "jenis_kelamin",
            "tanggal_lahir",
            "berat_lahir_kg",
            "panjang_lahir_cm",
            "memiliki_kms",
            "status_aktif",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class IbuHamilSerializer(serializers.ModelSerializer):
    """Serializer untuk data sasaran Ibu Hamil."""
    no_kk = serializers.CharField(source="keluarga.no_kk", read_only=True)

    class Meta:
        model = IbuHamil
        fields = [
            "id",
            "keluarga",
            "no_kk",
            "nik",
            "nama_lengkap",
            "tanggal_lahir",
            "hpht",
            "status_risiko",
            "status_aktif",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]