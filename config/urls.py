from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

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
    
    # Dokumentasi API Otomatis (OpenAPI / Swagger UI)
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]