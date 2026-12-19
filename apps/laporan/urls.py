from django.urls import path
from .views import ExportPemeriksaanBalitaCSVView, RekapSKDNView

urlpatterns = [
    path("skdn/", RekapSKDNView.as_view(), name="rekap-skdn"),
    path("export/balita.csv", ExportPemeriksaanBalitaCSVView.as_view(), name="export-balita-csv"),
]
