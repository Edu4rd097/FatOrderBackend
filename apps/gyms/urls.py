from rest_framework.routers import DefaultRouter

from .views import DisciplinaViewSet, GymViewSet, PlanDisciplinaViewSet, PlanViewSet

router = DefaultRouter()
router.register("gyms", GymViewSet, basename="gym")
router.register("disciplinas", DisciplinaViewSet, basename="disciplina")
router.register("planes", PlanViewSet, basename="plan")
router.register("plan-disciplinas", PlanDisciplinaViewSet, basename="plandisciplina")

urlpatterns = router.urls
