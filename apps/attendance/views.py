from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import EsCoachOAdmin
from apps.classes.models import Clase
from apps.subscriptions.models import Suscripcion

from .models import Asistencia
from .serializers import AsistenciaSerializer, CheckinSerializer

Usuario = get_user_model()


class AsistenciaViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Historial de asistencia (pantalla 'Mi nivel' del alumno, o vista de
    coach/admin por alumno/clase/periodo, spec 6.7 'Reportes').
    """

    serializer_class = AsistenciaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["usuario", "gym", "clase", "metodo"]

    def get_queryset(self):
        user = self.request.user
        qs = Asistencia.objects.select_related("usuario", "clase")
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        return qs.filter(usuario=user)

    @action(detail=False, methods=["post"], permission_classes=[EsCoachOAdmin])
    def checkin(self, request):
        """
        Flujo de check-in por QR (spec 3.3 y 8.3):
        1. Coach/recepcion escanea el QR del alumno.
        2. Se valida: usuario existe, suscripcion activa, plan cubre la
           clase/disciplina (si se manda clase_id).
        3. Si todo bien -> se crea el registro y responde 200.
        4. Si no -> responde 409 con el motivo (no bloquea siempre, solo
           alerta, segun gym.modo_atraso).
        """
        serializer = CheckinSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        qr_code = serializer.validated_data["qr_code"]
        clase_id = serializer.validated_data.get("clase_id")

        try:
            usuario = Usuario.objects.get(qr_code=qr_code)
        except Usuario.DoesNotExist:
            return Response(
                {"detail": "QR no reconocido."}, status=status.HTTP_404_NOT_FOUND
            )

        clase = None
        if clase_id:
            clase = Clase.objects.filter(pk=clase_id).first()

        suscripcion = (
            Suscripcion.objects.filter(usuario=usuario)
            .order_by("-fecha_fin")
            .first()
        )
        if suscripcion:
            suscripcion.marcar_vencida_si_aplica()

        al_corriente = bool(suscripcion and suscripcion.esta_al_corriente)
        gym = clase.gym if clase else (suscripcion.plan.gym if suscripcion else None)
        modo_bloqueo = gym.modo_atraso == "bloqueo" if gym else False

        motivo = None
        if not suscripcion:
            motivo = "El alumno no tiene ninguna suscripcion registrada."
        elif not al_corriente:
            motivo = "Pago vencido."
        elif clase and suscripcion.plan.horario_tipo == "fijo":
            disciplina_ids = set(
                suscripcion.plan.plan_disciplinas.values_list("disciplina_id", flat=True)
            )
            if clase.disciplina_id not in disciplina_ids:
                motivo = "La clase no esta incluida en el plan del alumno."

        if motivo and modo_bloqueo:
            return Response(
                {"detail": motivo, "usuario": usuario.get_full_name() or usuario.username},
                status=status.HTTP_409_CONFLICT,
            )

        asistencia = Asistencia.objects.create(
            usuario=usuario,
            gym=gym,
            clase=clase,
            estaba_al_corriente=al_corriente,
        )
        data = AsistenciaSerializer(asistencia).data
        if motivo:
            # Check-in exitoso pero con alerta para el staff (modo "alerta").
            data["alerta"] = motivo
        return Response(data, status=status.HTTP_201_CREATED)
