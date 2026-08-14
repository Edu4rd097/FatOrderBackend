from django.db import models


class Grado(models.Model):
    """
    Sistema de cinturones/grados (BJJ, Muay Thai). La promoción SIEMPRE
    la confirma el coach manualmente, nunca es automática (ver 6.1).
    """

    usuario = models.ForeignKey(
        "accounts.Usuario", on_delete=models.CASCADE, related_name="grados"
    )
    disciplina = models.ForeignKey(
        "gyms.Disciplina", on_delete=models.CASCADE, related_name="grados"
    )
    nivel = models.CharField(
        max_length=50, help_text="Ej. Azul, Violeta, Marrón, Negro"
    )
    grados_intermedios = models.PositiveSmallIntegerField(
        default=0, help_text="Rayas/graus dentro del nivel (0-4)"
    )
    fecha_obtencion = models.DateField()
    otorgado_por = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        related_name="grados_otorgados",
        limit_choices_to={"roles__rol": "coach"},
    )

    class Meta:
        db_table = "grados"
        ordering = ["-fecha_obtencion"]

    def __str__(self):
        return f"{self.usuario} - {self.disciplina.nombre} - {self.nivel}"


class EvaluacionCoach(models.Model):
    """
    Evaluación subjetiva del coach que alimenta el 'fighter score' de
    MMA/Striking y complementa el nivel en general (ver 3.4 y 6.3).
    """

    usuario = models.ForeignKey(
        "accounts.Usuario", on_delete=models.CASCADE, related_name="evaluaciones"
    )
    coach = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        related_name="evaluaciones_dadas",
        limit_choices_to={"roles__rol": "coach"},
    )
    fecha = models.DateField(auto_now_add=True)
    tecnica = models.PositiveSmallIntegerField(help_text="Escala 1-5")
    condicion_fisica = models.PositiveSmallIntegerField(help_text="Escala 1-5")
    sparring = models.PositiveSmallIntegerField(help_text="Escala 1-5")
    comentario = models.TextField(blank=True)

    class Meta:
        db_table = "evaluaciones_coach"
        ordering = ["-fecha"]

    def __str__(self):
        return f"Evaluación de {self.usuario} por {self.coach} ({self.fecha})"


class Competencia(models.Model):
    usuario = models.ForeignKey(
        "accounts.Usuario", on_delete=models.CASCADE, related_name="competencias"
    )
    nombre_competencia = models.CharField(max_length=150)
    fecha = models.DateField()
    resultado = models.CharField(max_length=100, blank=True)
    foto_evidencia_url = models.URLField(blank=True)

    class Meta:
        db_table = "competencias"
        ordering = ["-fecha"]

    def __str__(self):
        return f"{self.nombre_competencia} - {self.usuario}"


def calcular_fighter_score(usuario):
    """
    Modelo compuesto propuesto en 6.3 para MMA/Striking (no hay
    estándar de cinturones). Pesos: asistencia 25%, antigüedad 15%,
    técnica 20%, condición física 15%, sparring 15%. El 10% restante
    queda reservado a criterio del coach vía EvaluacionCoach.comentario
    para futuras iteraciones (ej. actitud).
    """
    from datetime import date

    from apps.attendance.models import Asistencia

    asistencias_totales = Asistencia.objects.filter(usuario=usuario).count()
    asistencia_score = min(asistencias_totales / 200, 1) * 25

    dias_activo = (date.today() - usuario.date_joined.date()).days
    antiguedad_score = min(dias_activo / 730, 1) * 15

    evaluaciones = EvaluacionCoach.objects.filter(usuario=usuario).order_by(
        "-fecha"
    )[:5]
    if evaluaciones:
        promedio = lambda campo: sum(getattr(e, campo) for e in evaluaciones) / len(
            evaluaciones
        )
        tecnica_score = (promedio("tecnica") / 5) * 20
        condicion_score = (promedio("condicion_fisica") / 5) * 15
        sparring_score = (promedio("sparring") / 5) * 15
    else:
        tecnica_score = condicion_score = sparring_score = 0

    total = (
        asistencia_score
        + antiguedad_score
        + tecnica_score
        + condicion_score
        + sparring_score
    )
    return {
        "total": round(total, 1),
        "asistencia": round(asistencia_score, 1),
        "antiguedad": round(antiguedad_score, 1),
        "tecnica": round(tecnica_score, 1),
        "condicion_fisica": round(condicion_score, 1),
        "sparring": round(sparring_score, 1),
    }
