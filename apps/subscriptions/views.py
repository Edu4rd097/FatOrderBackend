from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import EsCoachOAdmin

from .models import Suscripcion
from .serializers import SuscripcionSerializer


class SuscripcionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Las suscripciones se crean internamente al confirmarse un pago
    (Suscripcion.renovar, ver apps.payments), por eso este viewset es de
    solo lectura desde la API — evita que se manipulen fechas a mano.
    """

    serializer_class = SuscripcionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["estado", "plan", "usuario"]

    def get_queryset(self):
        user = self.request.user
        qs = Suscripcion.objects.select_related("plan", "usuario")
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        return qs.filter(usuario=user)

    @action(detail=False, methods=["get"])
    def actual(self, request):
        """GET /api/subscriptions/suscripciones/actual/ — pantalla Home del
        alumno: estado de membresia vigente."""
        suscripcion = (
            self.get_queryset()
            .filter(usuario=request.user)
            .order_by("-fecha_fin")
            .first()
        )
        if not suscripcion:
            return Response(None)
        suscripcion.marcar_vencida_si_aplica()
        return Response(self.get_serializer(suscripcion).data)
