from django.db import models


class Gym(models.Model):
    """Un gimnasio (soporte multi-tenant: todo cuelga de gym_id)."""

    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=255, blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    logo_url = models.URLField(blank=True)
    # Regla de negocio configurable: si un alumno se atrasa en el pago,
    # ¿se bloquea el acceso o solo se marca alerta al staff?
    BLOQUEO_CHOICES = (
        ("bloqueo", "Bloquear acceso al vencer"),
        ("alerta", "Solo alertar al staff"),
    )
    modo_atraso = models.CharField(
        max_length=10, choices=BLOQUEO_CHOICES, default="alerta"
    )
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "gyms"
        verbose_name = "Gym"
        verbose_name_plural = "Gyms"

    def __str__(self):
        return self.nombre


class Disciplina(models.Model):
    """BJJ, Muay Thai, MMA, Striking, Jiu Jitsu, Acrobacia, etc."""

    gym = models.ForeignKey(
        Gym, on_delete=models.CASCADE, related_name="disciplinas"
    )
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        db_table = "disciplinas"
        unique_together = ("gym", "nombre")

    def __str__(self):
        return f"{self.nombre} ({self.gym.nombre})"


class Plan(models.Model):
    """Planes de membresía. Ver tabla sección 3.1 del spec."""

    TIPO_CHOICES = (
        ("basica", "Básica"),
        ("plus", "Plus"),
        ("premium", "Premium"),
        ("jr", "Jr"),
        ("kids", "Kids"),
        ("clase_suelta", "Clase suelta"),
        ("inscripcion", "Inscripción"),
    )
    HORARIO_CHOICES = (
        ("fijo", "Fijo"),
        ("libre", "Libre"),
    )

    gym = models.ForeignKey(Gym, on_delete=models.CASCADE, related_name="planes")
    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    # Cuántas disciplinas distintas puede cursar (0 = ilimitado, para Premium)
    max_disciplinas = models.PositiveSmallIntegerField(default=1)
    horario_tipo = models.CharField(
        max_length=10, choices=HORARIO_CHOICES, default="fijo"
    )
    # Para "clase suelta": precio por clase individual vs paquete semanal
    es_clase_suelta = models.BooleanField(default=False)
    duracion_dias = models.PositiveSmallIntegerField(
        default=30, help_text="Días de vigencia al pagar este plan (30 = mensual)"
    )
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = "planes"

    def __str__(self):
        return f"{self.nombre} - ${self.precio}"

    @property
    def es_horario_libre(self):
        return self.horario_tipo == "libre"


class PlanDisciplina(models.Model):
    """Tabla puente: qué disciplinas cubre cada plan."""

    plan = models.ForeignKey(
        Plan, on_delete=models.CASCADE, related_name="plan_disciplinas"
    )
    disciplina = models.ForeignKey(
        Disciplina, on_delete=models.CASCADE, related_name="plan_disciplinas"
    )

    class Meta:
        db_table = "plan_disciplinas"
        unique_together = ("plan", "disciplina")

    def __str__(self):
        return f"{self.plan.nombre} -> {self.disciplina.nombre}"
