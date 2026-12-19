from datetime import date
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import ProfilPosyandu
from apps.layanan.models import JadwalPosyandu, JenisLayanan
from apps.pemeriksaan.models import PemeriksaanBalita
from apps.sasaran.models import Balita, Keluarga


class Command(BaseCommand):
    help = "Seed data awal Posyandu (profil, layanan, jadwal 12/2026, keluarga, balita, pemeriksaan)."

    def _model_fields(self, model):
        return {f.name for f in model._meta.fields if not f.primary_key}

    def _filter_defaults(self, model, raw: dict) -> dict:
        allowed = self._model_fields(model)
        return {k: v for k, v in raw.items() if k in allowed}

    @transaction.atomic
    def handle(self, *args, **options):
        # 1. Profil Posyandu
        profil_defaults = self._filter_defaults(
            ProfilPosyandu,
            {
                "nama": "Posyandu Mekar Sari",
                "nama_posyandu": "Posyandu Mekar Sari",
                "dusun": "Mekar Sari",
                "desa": "Teniga",
                "kecamatan": "Tanjung",
                "kabupaten": "Lombok Utara",
                "alamat": "Dusun Mekar Sari, Desa Teniga, Kec. Tanjung, Kab. Lombok Utara",
                "aktif": True,
            },
        )
        if profil_defaults:
            lookup_key = "nama" if "nama" in profil_defaults else ("nama_posyandu" if "nama_posyandu" in profil_defaults else None)
            if lookup_key:
                ProfilPosyandu.objects.get_or_create(
                    **{lookup_key: profil_defaults[lookup_key]},
                    defaults=profil_defaults,
                )
            else:
                if not ProfilPosyandu.objects.exists():
                    ProfilPosyandu.objects.create(**profil_defaults)

        # 2. Jenis Layanan (idempotent)
        layanan_items = [
            ("VIT-A-BIRU", "Vitamin A Kapsul Biru", "Vitamin", "100.000 IU (usia 6-11 bulan)"),
            ("VIT-A-MERAH", "Vitamin A Kapsul Merah", "Vitamin", "200.000 IU (usia 12-59 bulan)"),
            ("BCG", "Imunisasi BCG", "Imunisasi", "0,05 ml intrakutan"),
            ("PMT-BALITA", "PMT Pemulihan Balita", "PMT", "Biskuit/pangan lokal"),
        ]
        for kode, nama, kategori, ket in layanan_items:
            defaults = self._filter_defaults(
                JenisLayanan,
                {"nama": nama, "kategori": kategori, "keterangan": ket, "aktif": True},
            )
            if "kode" in self._model_fields(JenisLayanan):
                JenisLayanan.objects.get_or_create(kode=kode, defaults=defaults)
            elif "nama" in self._model_fields(JenisLayanan):
                JenisLayanan.objects.get_or_create(nama=nama, defaults=defaults)

        # 3. Keluarga (KK)
        kk_data = [
            ("5208011206260001", "Budianto", "Dusun Mekar Sari, Desa Teniga"),
            ("5208011206260002", "Lalu Hendra", "Dusun Mekar Sari, Desa Teniga"),
        ]
        keluarga_objs = {}
        for no_kk, kepala, alamat in kk_data:
            defaults = self._filter_defaults(
                Keluarga,
                {
                    "kepala_keluarga": kepala,
                    "nama_kepala_keluarga": kepala,
                    "alamat": alamat,
                    "dusun": "Mekar Sari",
                    "desa": "Teniga",
                },
            )
            obj, _ = Keluarga.objects.get_or_create(no_kk=no_kk, defaults=defaults)
            keluarga_objs[no_kk] = obj

        # 4. Balita (memiliki_kms=True agar masuk S & K di SKDN)
        balita_specs = [
            {
                "nik": "5208014104250001",
                "keluarga": keluarga_objs["5208011206260001"],
                "nama_lengkap": "Alya Putri",
                "jenis_kelamin": "P",
                "tanggal_lahir": date(2025, 4, 10),
                "memiliki_kms": True,
                "status_aktif": getattr(Balita.StatusAktif, "AKTIF", "AKTIF") if hasattr(Balita, "StatusAktif") else "AKTIF",
                "berat_kg": Decimal("9.8"),
                "tinggi_cm": Decimal("76.5"),
                "lingkar_kepala_cm": Decimal("45.0"),
                "lila_cm": Decimal("14.5"),
            },
            {
                "nik": "5208011508250002",
                "keluarga": keluarga_objs["5208011206260002"],
                "nama_lengkap": "Rizky Pratama",
                "jenis_kelamin": "L",
                "tanggal_lahir": date(2025, 8, 15),
                "memiliki_kms": True,
                "status_aktif": getattr(Balita.StatusAktif, "AKTIF", "AKTIF") if hasattr(Balita, "StatusAktif") else "AKTIF",
                "berat_kg": Decimal("8.6"),
                "tinggi_cm": Decimal("71.0"),
                "lingkar_kepala_cm": Decimal("43.5"),
                "lila_cm": Decimal("14.0"),
            },
        ]

        balita_objs = []
        for spec in balita_specs:
            defaults = self._filter_defaults(
                Balita,
                {
                    "keluarga": spec["keluarga"],
                    "nama_lengkap": spec["nama_lengkap"],
                    "jenis_kelamin": spec["jenis_kelamin"],
                    "tanggal_lahir": spec["tanggal_lahir"],
                    "memiliki_kms": spec["memiliki_kms"],
                    "status_aktif": spec["status_aktif"],
                },
            )
            balita, _ = Balita.objects.get_or_create(nik=spec["nik"], defaults=defaults)
            balita_objs.append((balita, spec))

        # 5. Jadwal Posyandu 12/2026
        jadwal_defaults = self._filter_defaults(
            JadwalPosyandu,
            {
                "tanggal": date(2026, 12, 18),
                "nama_kegiatan": "Penimbangan & Layanan Rutin Desember 2026",
                "lokasi": "Posyandu Mekar Sari",
                "is_closed": False,
            },
        )
        jadwal, _ = JadwalPosyandu.objects.get_or_create(
            bulan=12,
            tahun=2026,
            defaults=jadwal_defaults,
        )

        # 6. Pemeriksaan Balita (12/2026)
        periksa_fields = self._model_fields(PemeriksaanBalita)
        for balita, spec in balita_objs:
            if PemeriksaanBalita.objects.filter(jadwal=jadwal, balita=balita).exists():
                continue

            usia_bulan = max(
                1,
                (jadwal.tanggal.year - spec["tanggal_lahir"].year) * 12
                + (jadwal.tanggal.month - spec["tanggal_lahir"].month),
            )
            status_ntob = (
                getattr(PemeriksaanBalita.StatusNTOB, "NAIK", "N")
                if hasattr(PemeriksaanBalita, "StatusNTOB")
                else "N"
            )
            data = self._filter_defaults(
                PemeriksaanBalita,
                {
                    "jadwal": jadwal,
                    "balita": balita,
                    "tanggal_periksa": jadwal.tanggal,
                    "usia_bulan": usia_bulan,
                    "berat_badan_kg": spec["berat_kg"],
                    "tinggi_badan_cm": spec["tinggi_cm"],
                    "lingkar_kepala_cm": spec["lingkar_kepala_cm"],
                    "lila_cm": spec["lila_cm"],
                    "status_ntob": status_ntob,
                    "catatan_kader": "Data seed awal uji SKDN & export CSV.",
                },
            )
            PemeriksaanBalita.objects.create(**data)

        self.stdout.write(self.style.SUCCESS("OK: Seed data Posyandu 12/2026 selesai."))
