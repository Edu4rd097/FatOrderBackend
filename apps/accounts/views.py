import qrcode
import io
import base64

from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import RolUsuario
from .permissions import EsAdmin, EsCoachOAdmin
from .serializers import (
    CustomTokenObtainPairSerializer,
    RegistroUsuarioSerializer,
    RolUsuarioSerializer,
    UsuarioPerfilUpdateSerializer,
    UsuarioSerializer,
)

Usuario = get_user_model()


class LoginView(TokenObtainPairView):
    """POST /api/accounts/login/  {username, password}
    Regresa access, refresh, y el usuario con sus roles activos."""

    serializer_class = CustomTokenObtainPairSerializer


class RegistroView(generics.CreateAPIView):
    """Alta de alumno. En producción normalmente restringido a
    recepcion/admin; se deja abierto en modo development."""

    queryset = Usuario.objects.all()
    serializer_class = RegistroUsuarioSerializer
    permission_classes = [permissions.AllowAny]


class MiPerfilView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/accounts/me/ — pantalla 'Mi perfil' del alumno."""

    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

    def get_serializer_class(self):
        if self.request.method in ("PATCH", "PUT"):
            return UsuarioPerfilUpdateSerializer
        return UsuarioSerializer


class MiQRView(generics.GenericAPIView):
    """GET /api/accounts/me/qr/ — imagen QR en base64 para mostrarse offline
    (se guarda en Room/DataStore en Android o localStorage en Angular la
    primera vez que carga, spec 9.4)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        usuario = request.user
        img = qrcode.make(usuario.qr_code)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        qr_base64 = base64.b64encode(buffer.getvalue()).decode()
        return Response(
            {
                "qr_code": usuario.qr_code,
                "qr_image_base64": f"data:image/png;base64,{qr_base64}",
            }
        )


class UsuarioViewSet(viewsets.ReadOnlyModelViewSet):
    """Listado/detalle de usuarios — usado por coach (ver alumnos) y
    admin (CRUD de alumnos, spec 6.2)."""

    queryset = Usuario.objects.all().prefetch_related("roles")
    serializer_class = UsuarioSerializer
    permission_classes = [EsCoachOAdmin]
    filterset_fields = ["is_active"]
    search_fields = ["first_name", "last_name", "username", "email", "apodo"]

    def get_queryset(self):
        qs = super().get_queryset()
        gym_id = self.request.query_params.get("gym_id")
        rol = self.request.query_params.get("rol")
        if gym_id:
            qs = qs.filter(roles__gym_id=gym_id)
        if rol:
            qs = qs.filter(roles__rol=rol)
        return qs.distinct()

    @action(detail=False, methods=["get"], permission_classes=[EsCoachOAdmin])
    def sin_pago(self, request):
        """Alumnos sin pago al corriente — pantallas 5.4 (coach) y 6.1 (admin)."""
        from apps.subscriptions.models import Suscripcion

        gym_id = request.query_params.get("gym_id")
        alumnos_ids = (
            Suscripcion.objects.filter(estado=Suscripcion.VENCIDA)
            .values_list("usuario_id", flat=True)
            .distinct()
        )
        qs = self.get_queryset().filter(id__in=alumnos_ids)
        if gym_id:
            qs = qs.filter(roles__gym_id=gym_id)
        page = self.paginate_queryset(qs.distinct())
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)


class RolUsuarioViewSet(viewsets.ModelViewSet):
    """CRUD de roles — asignar/quitar rol de coach/admin a un usuario."""

    queryset = RolUsuario.objects.all()
    serializer_class = RolUsuarioSerializer
    permission_classes = [EsAdmin]
    filterset_fields = ["gym", "rol", "activo", "usuario"]
