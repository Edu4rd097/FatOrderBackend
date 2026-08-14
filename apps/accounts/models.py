from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """
    Usuario base del sistema. El rol NO vive aquí como campo fijo:
    un mismo usuario puede ser alumno en un gym y coach en otro (o ambos
    a la vez), por eso el rol vive en RolUsuario.
    """

    telefono = models.CharField(max_length=30, blank=True)
    apodo = models.CharField(max_length=50, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    peso_kg = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    estatura_cm = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    foto_url = models.URLField(blank=True)
    # Código QR permanente del usuario (identificador único usado en checkin)
    qr_code = models.CharField(max_length=64, unique=True, editable=False)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "usuarios"

    def save(self, *args, **kwargs):
        if not self.qr_code:
            import uuid

            self.qr_code = uuid.uuid4().hex
        super().save(*args, **kwargs)

    def __str__(self):
        return self.get_full_name() or self.username


class RolUsuario(models.Model):
    """
    Tabla de relación usuario <-> gym <-> rol.
    Un usuario puede tener varios registros (ej. alumno en un gym,
    coach en el mismo o en otro gym).
    """

    ALUMNO = "alumno"
    COACH = "coach"
    ADMIN = "admin"
    ROL_CHOICES = (
        (ALUMNO, "Alumno"),
        (COACH, "Coach"),
        (ADMIN, "Admin"),
    )

    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name="roles"
    )
    gym = models.ForeignKey(
        "gyms.Gym", on_delete=models.CASCADE, related_name="usuarios_roles"
    )
    rol = models.CharField(max_length=10, choices=ROL_CHOICES)
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "usuarios_roles"
        unique_together = ("usuario", "gym", "rol")

    def __str__(self):
        return f"{self.usuario} - {self.rol} @ {self.gym}"
