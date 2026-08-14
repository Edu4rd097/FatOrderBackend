from rest_framework import permissions, viewsets

from apps.accounts.permissions import EsAdmin

from .models import Disciplina, Gym, Plan, PlanDisciplina
from .serializers import (
    DisciplinaSerializer,
    GymSerializer,
    PlanDisciplinaSerializer,
    PlanSerializer,
)


class LecturaOAdminPermission(permissions.BasePermission):
    """Cualquier usuario autenticado puede leer (para armar pantallas de
    alumno/coach); solo admin puede escribir (spec 6.5 'Planes y precios')."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return EsAdmin().has_permission(request, view)


class GymViewSet(viewsets.ModelViewSet):
    queryset = Gym.objects.all()
    serializer_class = GymSerializer
    permission_classes = [LecturaOAdminPermission]
    filterset_fields = ["activo"]


class DisciplinaViewSet(viewsets.ModelViewSet):
    queryset = Disciplina.objects.all()
    serializer_class = DisciplinaSerializer
    permission_classes = [LecturaOAdminPermission]
    filterset_fields = ["gym", "activa"]


class PlanViewSet(viewsets.ModelViewSet):
    queryset = Plan.objects.all().prefetch_related("plan_disciplinas")
    serializer_class = PlanSerializer
    permission_classes = [LecturaOAdminPermission]
    filterset_fields = ["gym", "tipo", "activo", "horario_tipo"]


class PlanDisciplinaViewSet(viewsets.ModelViewSet):
    queryset = PlanDisciplina.objects.all()
    serializer_class = PlanDisciplinaSerializer
    permission_classes = [EsAdmin]
    filterset_fields = ["plan", "disciplina"]
