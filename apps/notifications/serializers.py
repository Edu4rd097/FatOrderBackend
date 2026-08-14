from rest_framework import serializers

from .models import Notificacion


class NotificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notificacion
        fields = [
            "id",
            "gym",
            "tipo",
            "titulo",
            "mensaje",
            "fecha_envio",
            "destinatario_usuario",
            "destinatario_clase",
            "destinatario_disciplina",
            "leida",
            "creado_por",
        ]
        read_only_fields = ["fecha_envio", "creado_por"]


class CrearAvisoSerializer(serializers.Serializer):
    """Pantalla 5.5/6.6: coach/admin crea y envia un aviso manual a todos
    o a un grupo filtrado (por clase o disciplina)."""

    gym = serializers.IntegerField()
    titulo = serializers.CharField(max_length=150)
    mensaje = serializers.CharField()
    destinatario_clase = serializers.IntegerField(required=False, allow_null=True)
    destinatario_disciplina = serializers.IntegerField(required=False, allow_null=True)
    destinatario_usuario = serializers.IntegerField(required=False, allow_null=True)
