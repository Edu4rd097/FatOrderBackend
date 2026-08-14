from rest_framework import serializers

from apps.gyms.models import Plan

from .models import Pago


class PagoSerializer(serializers.ModelSerializer):
    plan_nombre = serializers.CharField(source="plan.nombre", read_only=True)
    usuario_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Pago
        fields = [
            "id",
            "suscripcion",
            "usuario",
            "usuario_nombre",
            "plan",
            "plan_nombre",
            "monto",
            "fecha_pago",
            "metodo",
            "estado",
            "referencia_pasarela",
            "comprobante_url",
            "recibo_pdf_url",
            "validado_por",
            "validado_en",
        ]
        read_only_fields = [
            "usuario",
            "monto",
            "estado",
            "fecha_pago",
            "recibo_pdf_url",
            "validado_por",
            "validado_en",
        ]

    def get_usuario_nombre(self, obj):
        return obj.usuario.get_full_name() or obj.usuario.username


class IniciarPagoSerializer(serializers.Serializer):
    """Pantalla 'Pagar mensualidad' (spec 4.3 / 3.2). El alumno elige plan
    y metodo; si es transferencia debe adjuntar comprobante_url (subido
    previamente, ej. a un bucket) y queda pendiente de validacion."""

    plan_id = serializers.PrimaryKeyRelatedField(queryset=Plan.objects.all())
    metodo = serializers.ChoiceField(choices=Pago.METODO_CHOICES)
    comprobante_url = serializers.URLField(required=False, allow_blank=True)
    # En un flujo real de tarjeta, aqui llegaria el token de la pasarela
    token_pasarela = serializers.CharField(required=False, allow_blank=True)


class ValidarTransferenciaSerializer(serializers.Serializer):
    aprobar = serializers.BooleanField()
