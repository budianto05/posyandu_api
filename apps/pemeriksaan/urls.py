from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    PemberianLayananViewSet,
    PemeriksaanBalitaViewSet,
    PemeriksaanBumilViewSet,
)

router = DefaultRouter()
router.register("balita", PemeriksaanBalitaViewSet, basename="pemeriksaan-balita")
router.register("layanan", PemberianLayananViewSet, basename="pemberian-layanan")
router.register("ibu-hamil", PemeriksaanBumilViewSet, basename="pemeriksaan-bumil")

urlpatterns = [
    path("", include(router.urls)),
]
