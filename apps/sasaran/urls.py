from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import BalitaViewSet, IbuHamilViewSet, KeluargaViewSet

router = DefaultRouter()
router.register("keluarga", KeluargaViewSet, basename="keluarga")
router.register("balita", BalitaViewSet, basename="balita")
router.register("ibu-hamil", IbuHamilViewSet, basename="ibu-hamil")

urlpatterns = [
    path("", include(router.urls)),
]