from rest_framework.routers import DefaultRouter

from .views import CompetenciaViewSet, EvaluacionCoachViewSet, GradoViewSet, MiNivelView

router = DefaultRouter()
router.register("grados", GradoViewSet, basename="grado")
router.register("evaluaciones", EvaluacionCoachViewSet, basename="evaluacion")
router.register("competencias", CompetenciaViewSet, basename="competencia")
router.register("mi-nivel", MiNivelView, basename="mi-nivel")

urlpatterns = router.urls
