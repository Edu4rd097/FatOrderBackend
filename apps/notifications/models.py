from django.db import models


class Notificacion(models.Model):
    PAGO_PROXIMO = "pago_proximo"
    PAGO_CONFIRMADO = "pago_confirmado"
    CLASE_POR_COMENZAR = "clase_por_comenzar"
    COACH_CLASE_POR_COMENZAR = "coach_clase_por_comenzar"
    AVISO_GENERAL = "aviso_general"
    ALUMNO_SIN_PAGO = "alumno_sin_pago"
    TIPO_CHOICES = (
        (PAGO_PROXIMO, "Pago próximo a vencer"),
        (PAGO_CONFIRMADO, "Pago confirmado / recibo"),
        (CLASE_POR_COMENZAR, "Clase por comenzar"),
        (COACH_CLASE_POR_COMENZAR, "Coach: clase por comenzar"),
        (AVISO_GENERAL, "Aviso general / promo"),
        (ALUMNO_SIN_PAGO, "Alumno sin pago"),
    )

    gym = models.ForeignKey(
        "gyms.Gym", on_delete=models.CASCADE, related_name="notificaciones"
    )
    tipo = models.CharField(max_length=30, choices=TIPO_CHOICES)
    titulo = models.CharField(max_length=150)
    mensaje = models.TextField()
    fecha_envio = models.DateTimeField(auto_now_add=True)
    # Si es null, va dirigida a destinatario_grupo o a todo el gym
    destinatario_usuario = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notificaciones",
    )
    destinatario_clase = models.ForeignKey(
        "classes.Clase",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notificaciones",
    )
    destinatario_disciplina = models.ForeignKey(
        "gyms.Disciplina",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="notificaciones",
    )
    leida = models.BooleanField(default=False)
    creado_por = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notificaciones_creadas",
        help_text="Admin/coach que creó un aviso manual",
    )

    class Meta:
        db_table = "notificaciones"
        ordering = ["-fecha_envio"]

    def __str__(self):
        return f"[{self.tipo}] {self.titulo}"
