from datetime import timedelta

from django.db import models
from django.utils import timezone


class Suscripcion(models.Model):
    ACTIVA = "activa"
    VENCIDA = "vencida"
    CANCELADA = "cancelada"
    ESTADO_CHOICES = (
        (ACTIVA, "Activa"),
        (VENCIDA, "Vencida"),
        (CANCELADA, "Cancelada"),
    )

    usuario = models.ForeignKey(
        "accounts.Usuario", on_delete=models.CASCADE, related_name="suscripciones"
    )
    plan = models.ForeignKey(
        "gyms.Plan", on_delete=models.PROTECT, related_name="suscripciones"
    )
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    estado = models.CharField(
        max_length=10, choices=ESTADO_CHOICES, default=ACTIVA
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "suscripciones"
        indexes = [
            models.Index(fields=["usuario", "estado"]),
        ]

    def __str__(self):
        return f"{self.usuario} - {self.plan.nombre} ({self.estado})"

    @property
    def esta_al_corriente(self):
        return self.estado == self.ACTIVA and self.fecha_fin >= timezone.now().date()

    @classmethod
    def renovar(cls, usuario, plan, fecha_pago=None):
        """
        Crea o extiende la suscripción del alumno para el plan indicado.
        Regla 3.2: +30 días (o duracion_dias del plan) desde el pago, o
        desde el vencimiento anterior si pagó antes de que venciera.
        """
        fecha_pago = fecha_pago or timezone.now().date()
        vigente = (
            cls.objects.filter(
                usuario=usuario, plan=plan, estado=cls.ACTIVA, fecha_fin__gte=fecha_pago
            )
            .order_by("-fecha_fin")
            .first()
        )
        if vigente:
            vigente.fecha_fin = vigente.fecha_fin + timedelta(days=plan.duracion_dias)
            vigente.save(update_fields=["fecha_fin"])
            return vigente

        return cls.objects.create(
            usuario=usuario,
            plan=plan,
            fecha_inicio=fecha_pago,
            fecha_fin=fecha_pago + timedelta(days=plan.duracion_dias),
            estado=cls.ACTIVA,
        )

    def marcar_vencida_si_aplica(self):
        if self.estado == self.ACTIVA and self.fecha_fin < timezone.now().date():
            self.estado = self.VENCIDA
            self.save(update_fields=["estado"])
