from rest_framework import serializers

from .models import Clase


class ClaseSerializer(serializers.ModelSerializer):
    disciplina_nombre = serializers.CharField(source="disciplina.nombre", read_only=True)
    coach_nombre = serializers.SerializerMethodField()
    dia_semana_display = serializers.CharField(source="get_dia_semana_display", read_only=True)

    class Meta:
        model = Clase
        fields = [
            "id",
            "gym",
            "disciplina",
            "disciplina_nombre",
            "coach",
            "coach_nombre",
            "dia_semana",
            "dia_semana_display",
            "hora_inicio",
            "hora_fin",
            "cupo_maximo",
            "tipo",
            "activa",
        ]

    def get_coach_nombre(self, obj):
        return obj.coach.get_full_name() if obj.coach else None
