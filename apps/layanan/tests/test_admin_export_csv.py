import csv
import io
import zipfile
from datetime import date
from decimal import Decimal

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse

from apps.layanan.admin import JadwalPosyanduAdmin, export_pemeriksaan_balita_csv
from apps.layanan.models import JadwalPosyandu
from apps.pemeriksaan.models import PemeriksaanBalita
from apps.sasaran.models import Balita, Keluarga


class JadwalPosyanduAdminExportCSVTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin_user = User.objects.create_superuser(
            username="admin_test",
            email="admin@example.com",
            password="Password123!",
        )
        self.factory = RequestFactory()
        self.admin_site = JadwalPosyanduAdmin(JadwalPosyandu, admin.site)

        kk = Keluarga.objects.create(no_kk="5208011206268801")
        self.balita = Balita.objects.create(
            keluarga=kk,
            nik="5208014104258801",
            nama_lengkap="Alya Admin",
            jenis_kelamin="P",
            tanggal_lahir=date(2025, 4, 10),
            memiliki_kms=True,
            status_aktif=Balita.StatusAktif.AKTIF,
        )

        self.jadwal_des = JadwalPosyandu.objects.create(
            bulan=12,
            tahun=2026,
            tanggal=date(2026, 12, 18),
            is_closed=False,
        )
        self.jadwal_nov = JadwalPosyandu.objects.create(
            bulan=11,
            tahun=2026,
            tanggal=date(2026, 11, 18),
            is_closed=True,
        )

        PemeriksaanBalita.objects.create(
            jadwal=self.jadwal_des,
            balita=self.balita,
            usia_bulan=20,
            berat_badan_kg=Decimal("9.80"),
            tinggi_badan_cm=Decimal("76.50"),
            status_ntob=PemeriksaanBalita.StatusNTOB.NAIK,
            catatan_kader="Cek admin Des",
        )
        PemeriksaanBalita.objects.create(
            jadwal=self.jadwal_nov,
            balita=self.balita,
            usia_bulan=19,
            berat_badan_kg=Decimal("9.50"),
            tinggi_badan_cm=Decimal("75.00"),
            status_ntob=PemeriksaanBalita.StatusNTOB.NAIK,
            catatan_kader="Cek admin Nov",
        )

    def test_action_export_csv_satu_jadwal(self):
        request = self.factory.post("/admin/layanan/jadwalposyandu/")
        request.user = self.admin_user

        qs = JadwalPosyandu.objects.filter(pk=self.jadwal_des.pk)
        response = export_pemeriksaan_balita_csv(self.admin_site, request, qs)

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn("pemeriksaan_balita_2026_12.csv", response["Content-Disposition"])

        rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1], "NIK Balita")
        self.assertEqual(rows[1][1], "5208014104258801")
        self.assertEqual(rows[1][2], "Alya Admin")

    def test_action_export_zip_lebih_dari_satu_jadwal(self):
        request = self.factory.post("/admin/layanan/jadwalposyandu/")
        request.user = self.admin_user

        qs = JadwalPosyandu.objects.filter(pk__in=[self.jadwal_des.pk, self.jadwal_nov.pk])
        response = export_pemeriksaan_balita_csv(self.admin_site, request, qs)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/zip")
        self.assertIn("rekap_pemeriksaan_balita_", response["Content-Disposition"])

        with zipfile.ZipFile(io.BytesIO(response.content), "r") as zf:
            names = sorted(zf.namelist())
            self.assertEqual(
                names,
                [
                    "pemeriksaan_balita_2026_11.csv",
                    "pemeriksaan_balita_2026_12.csv",
                ],
            )
            nov_rows = list(csv.reader(io.StringIO(zf.read("pemeriksaan_balita_2026_11.csv").decode("utf-8-sig"))))
            des_rows = list(csv.reader(io.StringIO(zf.read("pemeriksaan_balita_2026_12.csv").decode("utf-8-sig"))))
            self.assertEqual(nov_rows[1][-1], "Cek admin Nov")
            self.assertEqual(des_rows[1][-1], "Cek admin Des")

    def test_changelist_post_menjalankan_action_zip(self):
        self.client.force_login(self.admin_user)
        url = reverse("admin:layanan_jadwalposyandu_changelist")

        response = self.client.post(
            url,
            {
                "action": "export_pemeriksaan_balita_csv",
                "_selected_action": [str(self.jadwal_nov.pk), str(self.jadwal_des.pk)],
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/zip")
        with zipfile.ZipFile(io.BytesIO(response.content), "r") as zf:
            self.assertEqual(len(zf.namelist()), 2)
