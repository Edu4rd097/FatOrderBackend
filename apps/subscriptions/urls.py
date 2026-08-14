from rest_framework.routers import DefaultRouter

from .views import SuscripcionViewSet

router = DefaultRouter()
router.register("suscripciones", SuscripcionViewSet, basename="suscripcion")

urlpatterns = router.urls
