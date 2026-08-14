from django.db import models


class Asistencia(models.Model):
    QR = "qr"
    MANUAL = "manual"
    METODO_CHOICES = (
        (QR, "QR"),
        (MANUAL, "Manual"),
    )

    usuario = models.ForeignKey(
        "accounts.Usuario", on_delete=models.CASCADE, related_name="asistencias"
    )
    gym = models.ForeignKey(
        "gyms.Gym", on_delete=models.CASCADE, related_name="asistencias"
    )
    clase = models.ForeignKey(
        "classes.Clase",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="asistencias",
    )
    fecha_hora = models.DateTimeField(auto_now_add=True)
    metodo = models.CharField(max_length=10, choices=METODO_CHOICES, default=QR)
    # Se registra si al momento del check-in el alumno estaba al corriente,
    # útil para reportes históricos aunque luego pague.
    estaba_al_corriente = models.BooleanField(default=True)

    class Meta:
        db_table = "asistencias"
        indexes = [
            models.Index(fields=["usuario", "fecha_hora"]),
        ]
        ordering = ["-fecha_hora"]

    def __str__(self):
        return f"{self.usuario} - {self.fecha_hora:%Y-%m-%d %H:%M}"
