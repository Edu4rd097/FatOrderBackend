from rest_framework.routers import DefaultRouter

from .views import ClaseViewSet

router = DefaultRouter()
router.register("clases", ClaseViewSet, basename="clase")

urlpatterns = router.urls
