import csv
import io
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import NoReverseMatch, reverse
from rest_framework.test import APIClient, APITestCase

from apps.layanan.models import JadwalPosyandu
from apps.pemeriksaan.models import PemeriksaanBalita
from apps.sasaran.models import Balita, Keluarga


def _resolve_url(name: str, fallback: str) -> str:
    try:
        return reverse(name)
    except NoReverseMatch:
        return fallback


class LaporanAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()
        username = "kader_test"
        password = "Password123!"
        user, _ = User.objects.get_or_create(
            username=username,
            defaults={"is_active": True},
        )
        user.set_password(password)
        user.save()

        self.client = APIClient()
        login_url = _resolve_url("token_obtain_pair", "/api/v1/auth/login/")
        res = self.client.post(
            login_url,
            {"username": username, "password": password},
            format="json",
        )
        self.assertEqual(res.status_code, 200, res.content)
        token = res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        self.skdn_url = _resolve_url("rekap-skdn", "/api/v1/laporan/skdn/")
        self.csv_url = _resolve_url("export-balita-csv", "/api/v1/laporan/export/balita.csv")

    def test_skdn_dan_csv_jadwal_tertutup(self):
        kk = Keluarga.objects.create(no_kk="5208011206269909")
        balita = Balita.objects.create(
            keluarga=kk,
            nik="5208014104259909",
            nama_lengkap="Balita Terkunci",
            jenis_kelamin="P",
            tanggal_lahir=date(2025, 4, 10),
            memiliki_kms=True,
            status_aktif=Balita.StatusAktif.AKTIF,
        )

        jadwal_tertutup = JadwalPosyandu.objects.create(
            bulan=11,
            tahun=2026,
            tanggal=date(2026, 11, 18),
            is_closed=True,
        )

        PemeriksaanBalita.objects.create(
            jadwal=jadwal_tertutup,
            balita=balita,
            usia_bulan=19,
            berat_badan_kg=Decimal("9.50"),
            tinggi_badan_cm=Decimal("75.00"),
            status_ntob=PemeriksaanBalita.StatusNTOB.NAIK,
            catatan_kader="Tutup buku",
        )

        res_skdn = self.client.get(self.skdn_url, {"bulan": 11, "tahun": 2026})
        self.assertEqual(res_skdn.status_code, 200)
        self.assertTrue(res_skdn.data["jadwal_ditemukan"])
        self.assertTrue(res_skdn.data["is_closed"])
        self.assertEqual(res_skdn.data["D"], 1)

        res_csv = self.client.get(self.csv_url, {"bulan": 11, "tahun": 2026})
        self.assertEqual(res_csv.status_code, 200)
        self.assertIn("Balita Terkunci", res_csv.content.decode("utf-8-sig"))
    
    def test_skdn_tanpa_jadwal_mengembalikan_nol(self):
        res = self.client.get(self.skdn_url, {"bulan": 12, "tahun": 2026})

        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.data["jadwal_ditemukan"])
        self.assertEqual(res.data["S"], 0)
        self.assertEqual(res.data["K"], 0)
        self.assertEqual(res.data["D"], 0)
        self.assertEqual(res.data["N"], 0)

    def test_skdn_dan_export_csv_dengan_data_pemeriksaan(self):
        kk = Keluarga.objects.create(no_kk="5208011206269901")
        balita_kms = Balita.objects.create(
            keluarga=kk,
            nik="5208014104259901",
            nama_lengkap="Alya Uji",
            jenis_kelamin="P",
            tanggal_lahir=date(2025, 4, 10),
            memiliki_kms=True,
            status_aktif=Balita.StatusAktif.AKTIF,
        )
        Balita.objects.create(
            keluarga=kk,
            nik="5208014104259902",
            nama_lengkap="Balita Non KMS",
            jenis_kelamin="L",
            tanggal_lahir=date(2025, 5, 10),
            memiliki_kms=False,
            status_aktif=Balita.StatusAktif.AKTIF,
        )

        jadwal = JadwalPosyandu.objects.create(
            bulan=12,
            tahun=2026,
            tanggal=date(2026, 12, 18),
            is_closed=False,
        )

        PemeriksaanBalita.objects.create(
            jadwal=jadwal,
            balita=balita_kms,
            usia_bulan=20,
            berat_badan_kg=Decimal("9.80"),
            tinggi_badan_cm=Decimal("76.50"),
            status_ntob=PemeriksaanBalita.StatusNTOB.NAIK,
            catatan_kader="Normal",
        )

        # 1. Uji SKDN
        res_skdn = self.client.get(self.skdn_url, {"bulan": 12, "tahun": 2026})
        self.assertEqual(res_skdn.status_code, 200)
        self.assertTrue(res_skdn.data["jadwal_ditemukan"])
        self.assertEqual(res_skdn.data["S"], 2)
        self.assertEqual(res_skdn.data["K"], 1)
        self.assertEqual(res_skdn.data["D"], 1)
        self.assertEqual(res_skdn.data["N"], 1)
        self.assertEqual(res_skdn.data["persen_ds"], 50.0)
        self.assertEqual(res_skdn.data["persen_ns_d"], 100.0)

        # 2. Uji Export CSV
        res_csv = self.client.get(self.csv_url, {"bulan": 12, "tahun": 2026})
        self.assertEqual(res_csv.status_code, 200)
        self.assertIn("text/csv", res_csv["Content-Type"])
        self.assertIn("pemeriksaan_balita_2026_12.csv", res_csv["Content-Disposition"])

        content = res_csv.content.decode("utf-8-sig")
        rows = list(csv.reader(io.StringIO(content)))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1], "NIK Balita")
        self.assertEqual(rows[1][1], "5208014104259901")
        self.assertEqual(rows[1][2], "Alya Uji")

    def test_laporan_parameter_bulan_tidak_valid(self):
        res = self.client.get(self.skdn_url, {"bulan": 13, "tahun": 2026})
        self.assertEqual(res.status_code, 400)
