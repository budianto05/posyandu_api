from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.laporan.views import DashboardView, RekapSKDNPageView
from apps.sasaran.page_views import (
    pemeriksaan_tambah_page,
    peserta_detail_page,
    peserta_list_page,
    peserta_tambah_page,
)

urlpatterns = [
    # Panel Admin bawaan Django
    path("admin/", admin.site.urls),

    # Autentikasi JWT (Login & Perpanjang Token)
    path("api/v1/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # Modul API Bisnis
    path("api/v1/sasaran/", include("apps.sasaran.urls")),
    path("api/v1/layanan/", include("apps.layanan.urls")),
    path("api/v1/pemeriksaan/", include("apps.pemeriksaan.urls")),
    path("api/v1/laporan/", include("apps.laporan.urls")),

    # Halaman Peserta & Pemeriksaan (rute statis harus di atas rute dinamis)
    path("peserta/", peserta_list_page, name="peserta-list-page"),
    path("peserta/tambah/", peserta_tambah_page, name="peserta-tambah-page"),
    path(
        "peserta/balita/<int:pk>/pemeriksaan/tambah/",
        pemeriksaan_tambah_page,
        name="pemeriksaan-tambah-page",
    ),
    path(
        "peserta/<str:jenis>/<int:pk>/",
        peserta_detail_page,
        name="peserta-detail-page",
    ),

    # Halaman Utama & Auth
    path("", DashboardView.as_view(), name="home"),
    path(
        "login/",
        LoginView.as_view(
            template_name="auth/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("rekap-skdn/", RekapSKDNPageView.as_view(), name="rekap-skdn-page"),

    # Dokumentasi API Otomatis (OpenAPI / Swagger UI)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]