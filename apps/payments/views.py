from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import EsAdmin
from apps.subscriptions.models import Suscripcion

from .models import Pago
from .receipts import generar_recibo_pdf
from .serializers import IniciarPagoSerializer, PagoSerializer, ValidarTransferenciaSerializer


class PagoViewSet(viewsets.ModelViewSet):
    """
    Flujo de pago (spec 3.2):
    - POST /pagos/pagar/  -> inicia un pago (tarjeta = se completa al toque;
      transferencia = queda pendiente de validacion por admin).
    - POST /pagos/{id}/validar/  -> admin aprueba/rechaza una transferencia.
    - GET /pagos/  -> historial de pagos del alumno (o todos si es admin/coach).
    - GET /pagos/pendientes/  -> pantalla admin 'Pagos pendientes de validar'.
    """

    serializer_class = PagoSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["estado", "metodo", "plan"]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        qs = Pago.objects.select_related("plan", "usuario").order_by("-fecha_pago")
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        return qs.filter(usuario=user)

    @action(detail=False, methods=["post"])
    def pagar(self, request):
        """Inicia/confirma un pago de mensualidad."""
        serializer = IniciarPagoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        plan = data["plan_id"]
        metodo = data["metodo"]

        pago = Pago.objects.create(
            usuario=request.user,
            plan=plan,
            monto=plan.precio,
            metodo=metodo,
            comprobante_url=data.get("comprobante_url", ""),
        )

        if metodo == Pago.TRANSFERENCIA:
            pago.estado = Pago.PENDIENTE
            pago.save(update_fields=["estado"])
            return Response(
                PagoSerializer(pago).data, status=status.HTTP_201_CREATED
            )

        # TDD/TDC: en este scaffold se simula confirmacion automatica de la
        # pasarela (Stripe/Mercado Pago se conectarian aqui via webhook,
        # spec 8.2). Se deja el punto de integracion senalado.
        pago.estado = Pago.COMPLETADO
        pago.referencia_pasarela = data.get("token_pasarela", "") or f"SIM-{pago.pk}"
        pago.save(update_fields=["estado", "referencia_pasarela"])
        self._confirmar_pago(pago)
        return Response(PagoSerializer(pago).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[EsAdmin])
    def validar(self, request, pk=None):
        """Admin confirma/rechaza una transferencia pendiente (spec 3.2 punto 3)."""
        pago = self.get_object()
        if pago.metodo != Pago.TRANSFERENCIA or pago.estado != Pago.PENDIENTE:
            return Response(
                {"detail": "Solo se pueden validar transferencias pendientes."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = ValidarTransferenciaSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        pago.validado_por = request.user
        pago.validado_en = timezone.now()
        if serializer.validated_data["aprobar"]:
            pago.estado = Pago.COMPLETADO
            pago.save(update_fields=["estado", "validado_por", "validado_en"])
            self._confirmar_pago(pago)
        else:
            pago.estado = Pago.FALLIDO
            pago.save(update_fields=["estado", "validado_por", "validado_en"])
        return Response(PagoSerializer(pago).data)

    @action(detail=False, methods=["get"], permission_classes=[EsAdmin])
    def pendientes(self, request):
        qs = self.get_queryset().filter(estado=Pago.PENDIENTE)
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def _confirmar_pago(self, pago):
        """Al confirmarse (tarjeta automatico / transferencia validada):
        crea o renueva la suscripcion, genera el recibo PDF y dispara la
        notificacion de pago confirmado (spec 3.2 punto 3)."""
        suscripcion = Suscripcion.renovar(usuario=pago.usuario, plan=pago.plan)
        pago.suscripcion = suscripcion
        pago.save(update_fields=["suscripcion"])
        generar_recibo_pdf(pago)

        from apps.notifications.models import Notificacion

        Notificacion.objects.create(
            gym=suscripcion.plan.gym,
            tipo=Notificacion.PAGO_CONFIRMADO,
            titulo="Pago confirmado",
            mensaje=(
                f"Tu pago de ${pago.monto} para el plan {pago.plan.nombre} "
                f"fue confirmado. Tu membresia es valida hasta {suscripcion.fecha_fin}."
            ),
            destinatario_usuario=pago.usuario,
        )
