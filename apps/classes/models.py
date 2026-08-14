from django.db import models


class Clase(models.Model):
    """
    Clase de horario preestablecido (calendario fijo del gym).
    NOTA: por instrucción explícita del proyecto, NO existe sistema de
    reservas (`reservas_clase`). El alumno asiste directamente a las
    clases fijas que su plan cubre; el control se hace en `attendance`.
    """

    DIA_CHOICES = (
        (0, "Lunes"),
        (1, "Martes"),
        (2, "Miércoles"),
        (3, "Jueves"),
        (4, "Viernes"),
        (5, "Sábado"),
        (6, "Domingo"),
    )
    TIPO_CHOICES = (
        ("kids", "Kids"),
        ("adulto", "Adulto"),
        ("mma", "MMA"),
    )

    gym = models.ForeignKey(
        "gyms.Gym", on_delete=models.CASCADE, related_name="clases"
    )
    disciplina = models.ForeignKey(
        "gyms.Disciplina", on_delete=models.CASCADE, related_name="clases"
    )
    coach = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        related_name="clases_impartidas",
        limit_choices_to={"roles__rol": "coach"},
    )
    dia_semana = models.PositiveSmallIntegerField(choices=DIA_CHOICES)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    cupo_maximo = models.PositiveSmallIntegerField(default=25)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, default="adulto")
    activa = models.BooleanField(default=True)

    class Meta:
        db_table = "clases"
        ordering = ["dia_semana", "hora_inicio"]

    def __str__(self):
        return (
            f"{self.disciplina.nombre} - {self.get_dia_semana_display()} "
            f"{self.hora_inicio.strftime('%H:%M')}"
        )
