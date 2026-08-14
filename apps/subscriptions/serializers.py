from rest_framework import serializers

from .models import Suscripcion


class SuscripcionSerializer(serializers.ModelSerializer):
    plan_nombre = serializers.CharField(source="plan.nombre", read_only=True)
    usuario_nombre = serializers.SerializerMethodField()
    esta_al_corriente = serializers.BooleanField(read_only=True)

    class Meta:
        model = Suscripcion
        fields = [
            "id",
            "usuario",
            "usuario_nombre",
            "plan",
            "plan_nombre",
            "fecha_inicio",
            "fecha_fin",
            "estado",
            "esta_al_corriente",
            "creado_en",
        ]
        read_only_fields = ["fecha_inicio", "fecha_fin", "estado", "creado_en"]

    def get_usuario_nombre(self, obj):
        return obj.usuario.get_full_name() or obj.usuario.username
