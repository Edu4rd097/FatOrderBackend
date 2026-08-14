from django.db import models


class Pago(models.Model):
    TDD = "tdd"
    TDC = "tdc"
    TRANSFERENCIA = "transferencia"
    METODO_CHOICES = (
        (TDD, "Tarjeta de débito"),
        (TDC, "Tarjeta de crédito"),
        (TRANSFERENCIA, "Transferencia"),
    )

    COMPLETADO = "completado"
    PENDIENTE = "pendiente"
    FALLIDO = "fallido"
    ESTADO_CHOICES = (
        (COMPLETADO, "Completado"),
        (PENDIENTE, "Pendiente de validación"),
        (FALLIDO, "Fallido"),
    )

    suscripcion = models.ForeignKey(
        "subscriptions.Suscripcion",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pagos",
    )
    usuario = models.ForeignKey(
        "accounts.Usuario", on_delete=models.CASCADE, related_name="pagos"
    )
    plan = models.ForeignKey("gyms.Plan", on_delete=models.PROTECT)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_pago = models.DateTimeField(auto_now_add=True)
    metodo = models.CharField(max_length=15, choices=METODO_CHOICES)
    estado = models.CharField(
        max_length=12, choices=ESTADO_CHOICES, default=PENDIENTE
    )
    referencia_pasarela = models.CharField(max_length=100, blank=True)
    comprobante_url = models.URLField(
        blank=True, help_text="Comprobante subido para pagos por transferencia"
    )
    recibo_pdf_url = models.URLField(blank=True)
    validado_por = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pagos_validados",
        help_text="Admin que confirmó una transferencia",
    )
    validado_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "pagos"
        indexes = [
            models.Index(fields=["suscripcion", "estado"]),
        ]

    def __str__(self):
        return f"Pago #{self.pk} - {self.usuario} - ${self.monto} ({self.estado})"
