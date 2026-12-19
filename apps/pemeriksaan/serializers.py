from rest_framework import serializers
from .models import PemberianLayanan, PemeriksaanBalita, PemeriksaanBumil
from .services import hitung_usia_bulan, tentukan_status_ntob


class PemberianLayananSerializer(serializers.ModelSerializer):
    nama_layanan = serializers.CharField(source="jenis_layanan.nama", read_only=True)
    kategori = serializers.CharField(source="jenis_layanan.kategori", read_only=True)

    class Meta:
        model = PemberianLayanan
        fields = [
            "id",
            "pemeriksaan_balita",
            "jenis_layanan",
            "nama_layanan",
            "kategori",
            "dosis_atau_keterangan",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class PemeriksaanBalitaSerializer(serializers.ModelSerializer):
    nama_balita = serializers.CharField(source="balita.nama_lengkap", read_only=True)
    status_ntob_label = serializers.CharField(source="get_status_ntob_display", read_only=True)
    layanan_diberikan = PemberianLayananSerializer(many=True, read_only=True)

    class Meta:
        model = PemeriksaanBalita
        fields = [
            "id",
            "jadwal",
            "balita",
            "nama_balita",
            "berat_badan_kg",
            "tinggi_badan_cm",
            "lingkar_kepala_cm",
            "lila_cm",
            "usia_bulan",
            "status_ntob",
            "status_ntob_label",
            "catatan_kader",
            "dicatat_oleh",
            "layanan_diberikan",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "usia_bulan",
            "status_ntob",
            "dicatat_oleh",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        jadwal = attrs.get("jadwal") or getattr(self.instance, "jadwal", None)
        if jadwal and jadwal.is_closed:
            raise serializers.ValidationError(
                "Jadwal Posyandu bulan ini sudah dikunci (tutup buku) dan tidak bisa diubah."
            )
        return attrs

    def create(self, validated_data):
        balita = validated_data["balita"]
        jadwal = validated_data["jadwal"]
        berat_badan = validated_data["berat_badan_kg"]

        validated_data["usia_bulan"] = hitung_usia_bulan(
            balita.tanggal_lahir, jadwal.tanggal
        )
        validated_data["status_ntob"] = tentukan_status_ntob(
            balita, jadwal, berat_badan
        )
        return super().create(validated_data)


class PemeriksaanBumilSerializer(serializers.ModelSerializer):
    nama_ibu_hamil = serializers.CharField(source="ibu_hamil.nama_lengkap", read_only=True)

    class Meta:
        model = PemeriksaanBumil
        fields = [
            "id",
            "jadwal",
            "ibu_hamil",
            "nama_ibu_hamil",
            "berat_badan_kg",
            "tekanan_darah",
            "lila_cm",
            "diberi_ttd",
            "catatan_bidan",
            "dicatat_oleh",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "dicatat_oleh", "created_at", "updated_at"]

    def validate(self, attrs):
        jadwal = attrs.get("jadwal") or getattr(self.instance, "jadwal", None)
        if jadwal and jadwal.is_closed:
            raise serializers.ValidationError(
                "Jadwal Posyandu bulan ini sudah dikunci (tutup buku) dan tidak bisa diubah."
            )
        return attrs
