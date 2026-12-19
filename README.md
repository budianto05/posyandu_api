# posyandu_api

Backend layanan Posyandu berbasis Django dan PostgreSQL (Docker) dengan export CSV/ZIP di Admin, laporan, dan test suite.

## Fitur Utama
- Manajemen jadwal dan layanan (`apps.layanan`)
- Data sasaran dan pemeriksaan (`apps.sasaran`, `apps.pemeriksaan`)
- Export CSV & ZIP di Django Admin (`JadwalPosyanduAdmin.export_pemeriksaan_balita_csv`)
- Laporan & pengujian otomatis (`apps.laporan`)