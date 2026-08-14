from datetime import date

from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import EsAdmin

from .models import Clase
from .serializers import ClaseSerializer


class LecturaOAdminPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return request.user and request.user.is_authenticated
        return EsAdmin().has_permission(request, view)


class ClaseViewSet(viewsets.ModelViewSet):
    """
    Catalogo de clases de horario fijo (spec: sin sistema de reservas —
    el calendario se administra en 6.4 'Clases y horarios' y el alumno
    solo visualiza en 4.2 'Mis clases' las que su plan cubre).
    """

    queryset = Clase.objects.select_related("disciplina", "coach", "gym")
    serializer_class = ClaseSerializer
    permission_classes = [LecturaOAdminPermission]
    filterset_fields = ["gym", "disciplina", "coach", "dia_semana", "tipo", "activa"]

    @action(detail=False, methods=["get"])
    def mis_clases(self, request):
        """
        Pantalla 4.2 'Mis clases' del alumno: calendario semanal filtrado
        por las disciplinas que cubre su plan vigente. Si el plan es
        horario libre (Premium), se muestran todas las clases activas.
        """
        from apps.subscriptions.models import Suscripcion

        suscripcion = (
            Suscripcion.objects.filter(usuario=request.user, estado=Suscripcion.ACTIVA)
            .order_by("-fecha_fin")
            .first()
        )
        qs = self.get_queryset().filter(activa=True)
        if not suscripcion:
            return Response([])

        plan = suscripcion.plan
        if not plan.es_horario_libre:
            disciplina_ids = plan.plan_disciplinas.values_list("disciplina_id", flat=True)
            qs = qs.filter(disciplina_id__in=disciplina_ids)

        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], permission_classes=[permissions.IsAuthenticated])
    def hoy(self, request):
        """Pantalla 5.1 del coach: 'Mis clases de hoy'."""
        hoy_idx = date.today().weekday()
        qs = self.get_queryset().filter(coach=request.user, dia_semana=hoy_idx, activa=True)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)
