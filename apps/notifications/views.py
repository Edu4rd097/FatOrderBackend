from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import EsCoachOAdmin

from .models import Notificacion
from .serializers import CrearAvisoSerializer, NotificacionSerializer


class NotificacionViewSet(viewsets.ModelViewSet):
    """Bandeja de notificaciones del alumno/coach (spec 4.7 y 5.5) y
    creacion de avisos manuales por coach/admin."""

    serializer_class = NotificacionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["tipo", "leida", "gym"]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        from django.db.models import Q

        user = self.request.user
        qs = Notificacion.objects.all()
        if user.is_staff or user.roles.filter(rol__in=["coach", "admin"], activo=True).exists():
            return qs
        gym_ids = user.roles.values_list("gym_id", flat=True)
        return qs.filter(
            Q(destinatario_usuario=user)
            | Q(destinatario_usuario__isnull=True, gym_id__in=gym_ids)
        ).distinct()

    @action(detail=False, methods=["post"], permission_classes=[EsCoachOAdmin])
    def crear_aviso(self, request):
        serializer = CrearAvisoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        notificacion = Notificacion.objects.create(
            gym_id=data["gym"],
            tipo=Notificacion.AVISO_GENERAL,
            titulo=data["titulo"],
            mensaje=data["mensaje"],
            destinatario_usuario_id=data.get("destinatario_usuario"),
            destinatario_clase_id=data.get("destinatario_clase"),
            destinatario_disciplina_id=data.get("destinatario_disciplina"),
            creado_por=request.user,
        )
        return Response(NotificacionSerializer(notificacion).data, status=201)

    @action(detail=True, methods=["patch"])
    def marcar_leida(self, request, pk=None):
        notificacion = self.get_object()
        notificacion.leida = True
        notificacion.save(update_fields=["leida"])
        return Response(NotificacionSerializer(notificacion).data)
