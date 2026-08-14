from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import EsCoachOAdmin
from apps.attendance.models import Asistencia

from .models import Competencia, EvaluacionCoach, Grado, calcular_fighter_score
from .serializers import (
    CompetenciaSerializer,
    EvaluacionCoachSerializer,
    GradoSerializer,
    MiNivelSerializer,
)


class GradoViewSet(viewsets.ModelViewSet):
    """
    La promocion de cinturon/grado SIEMPRE la confirma el coach
    manualmente (nunca automatica, spec 6.1).
    """

    serializer_class = GradoSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["usuario", "disciplina"]

    def get_queryset(self):
        qs = Grado.objects.select_related("disciplina", "otorgado_por")
        user = self.request.user
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        return qs.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(otorgado_por=self.request.user)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [EsCoachOAdmin()]
        return [permissions.IsAuthenticated()]


class EvaluacionCoachViewSet(viewsets.ModelViewSet):
    """Pantalla 5.3 del coach: 'agregar evaluacion' (tecnica, fuerza,
    resistencia/condicion, sparring — alimenta el fighter score)."""

    serializer_class = EvaluacionCoachSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["usuario", "coach"]

    def get_queryset(self):
        qs = EvaluacionCoach.objects.select_related("coach")
        user = self.request.user
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        return qs.filter(usuario=user)

    def perform_create(self, serializer):
        serializer.save(coach=self.request.user)

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [EsCoachOAdmin()]
        return [permissions.IsAuthenticated()]


class CompetenciaViewSet(viewsets.ModelViewSet):
    serializer_class = CompetenciaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["usuario"]

    def get_queryset(self):
        qs = Competencia.objects.all()
        user = self.request.user
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        return qs.filter(usuario=user)


class MiNivelView(viewsets.ViewSet):
    """GET /api/progress/mi-nivel/  — pantalla 4.6 completa del alumno."""

    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        usuario = request.user
        grados = Grado.objects.filter(usuario=usuario).select_related("disciplina")
        competencias = Competencia.objects.filter(usuario=usuario)
        evaluaciones = EvaluacionCoach.objects.filter(usuario=usuario)[:5]
        total_asistencias = Asistencia.objects.filter(usuario=usuario).count()

        data = {
            "grados": GradoSerializer(grados, many=True).data,
            "fighter_score": calcular_fighter_score(usuario),
            "total_asistencias": total_asistencias,
            "competencias": CompetenciaSerializer(competencias, many=True).data,
            "ultimas_evaluaciones": EvaluacionCoachSerializer(evaluaciones, many=True).data,
        }
        return Response(MiNivelSerializer(data).data)
