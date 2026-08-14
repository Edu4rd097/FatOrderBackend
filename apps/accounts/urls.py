from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import LoginView, MiPerfilView, MiQRView, RegistroView, RolUsuarioViewSet, UsuarioViewSet

router = DefaultRouter()
router.register("usuarios", UsuarioViewSet, basename="usuario")
router.register("roles", RolUsuarioViewSet, basename="rolusuario")

urlpatterns = [
    path("login/", LoginView.as_view(), name="login"),
    path("login/refresh/", TokenRefreshView.as_view(), name="login-refresh"),
    path("registro/", RegistroView.as_view(), name="registro"),
    path("me/", MiPerfilView.as_view(), name="mi-perfil"),
    path("me/qr/", MiQRView.as_view(), name="mi-qr"),
    path("", include(router.urls)),
]
