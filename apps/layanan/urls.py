from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import JadwalPosyanduViewSet, JenisLayananViewSet

router = DefaultRouter()
router.register("jadwal", JadwalPosyanduViewSet, basename="jadwal-posyandu")
router.register("jenis", JenisLayananViewSet, basename="jenis-layanan")

urlpatterns = [
    path("", include(router.urls)),
]