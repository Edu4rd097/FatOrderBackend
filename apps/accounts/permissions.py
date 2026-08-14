from rest_framework.permissions import BasePermission

from .models import RolUsuario


def usuario_tiene_rol(usuario, rol, gym_id=None):
    if not usuario or not usuario.is_authenticated:
        return False
    qs = usuario.roles.filter(rol=rol, activo=True)
    if gym_id:
        qs = qs.filter(gym_id=gym_id)
    return qs.exists()


class EsAlumno(BasePermission):
    message = "Se requiere rol de alumno."

    def has_permission(self, request, view):
        return usuario_tiene_rol(request.user, RolUsuario.ALUMNO)


class EsCoach(BasePermission):
    message = "Se requiere rol de coach."

    def has_permission(self, request, view):
        return usuario_tiene_rol(request.user, RolUsuario.COACH)


class EsAdmin(BasePermission):
    message = "Se requiere rol de administrador."

    def has_permission(self, request, view):
        return request.user.is_staff or usuario_tiene_rol(
            request.user, RolUsuario.ADMIN
        )


class EsCoachOAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_staff
            or usuario_tiene_rol(request.user, RolUsuario.COACH)
            or usuario_tiene_rol(request.user, RolUsuario.ADMIN)
        )
