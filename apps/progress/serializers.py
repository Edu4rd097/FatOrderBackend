from rest_framework import serializers

from .models import Competencia, EvaluacionCoach, Grado


class GradoSerializer(serializers.ModelSerializer):
    disciplina_nombre = serializers.CharField(source="disciplina.nombre", read_only=True)
    otorgado_por_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Grado
        fields = [
            "id",
            "usuario",
            "disciplina",
            "disciplina_nombre",
            "nivel",
            "grados_intermedios",
            "fecha_obtencion",
            "otorgado_por",
            "otorgado_por_nombre",
        ]
        read_only_fields = ["otorgado_por"]

    def get_otorgado_por_nombre(self, obj):
        return obj.otorgado_por.get_full_name() if obj.otorgado_por else None


class EvaluacionCoachSerializer(serializers.ModelSerializer):
    coach_nombre = serializers.SerializerMethodField()

    class Meta:
        model = EvaluacionCoach
        fields = [
            "id",
            "usuario",
            "coach",
            "coach_nombre",
            "fecha",
            "tecnica",
            "condicion_fisica",
            "sparring",
            "comentario",
        ]
        read_only_fields = ["coach", "fecha"]

    def get_coach_nombre(self, obj):
        return obj.coach.get_full_name() if obj.coach else None


class CompetenciaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Competencia
        fields = [
            "id",
            "usuario",
            "nombre_competencia",
            "fecha",
            "resultado",
            "foto_evidencia_url",
        ]


class MiNivelSerializer(serializers.Serializer):
    """Agregado para la pantalla 4.6 'Mi nivel': cinturon/grado actual por
    disciplina, fighter score (MMA/Striking), historial de asistencia y
    competencias — todo en una sola respuesta."""

    grados = GradoSerializer(many=True)
    fighter_score = serializers.DictField()
    total_asistencias = serializers.IntegerField()
    competencias = CompetenciaSerializer(many=True)
    ultimas_evaluaciones = EvaluacionCoachSerializer(many=True)
