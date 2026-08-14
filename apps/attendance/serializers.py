from rest_framework import serializers

from .models import Asistencia


class AsistenciaSerializer(serializers.ModelSerializer):
    usuario_nombre = serializers.SerializerMethodField()
    clase_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Asistencia
        fields = [
            "id",
            "usuario",
            "usuario_nombre",
            "gym",
            "clase",
            "clase_nombre",
            "fecha_hora",
            "metodo",
            "estaba_al_corriente",
        ]
        read_only_fields = fields

    def get_usuario_nombre(self, obj):
        return obj.usuario.get_full_name() or obj.usuario.username

    def get_clase_nombre(self, obj):
        return str(obj.clase) if obj.clase else None


class CheckinSerializer(serializers.Serializer):
    """POST /api/attendance/checkin/  {qr_code, clase_id}
    Ver flujo detallado en spec 8.3."""

    qr_code = serializers.CharField()
    clase_id = serializers.IntegerField(required=False, allow_null=True)
