from rest_framework import serializers

from .models import Disciplina, Gym, Plan, PlanDisciplina


class DisciplinaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disciplina
        fields = ["id", "gym", "nombre", "descripcion", "activa"]


class GymSerializer(serializers.ModelSerializer):
    disciplinas = DisciplinaSerializer(many=True, read_only=True)

    class Meta:
        model = Gym
        fields = [
            "id",
            "nombre",
            "direccion",
            "telefono",
            "logo_url",
            "modo_atraso",
            "activo",
            "creado_en",
            "disciplinas",
        ]


class PlanDisciplinaSerializer(serializers.ModelSerializer):
    disciplina_nombre = serializers.CharField(source="disciplina.nombre", read_only=True)

    class Meta:
        model = PlanDisciplina
        fields = ["id", "plan", "disciplina", "disciplina_nombre"]


class PlanSerializer(serializers.ModelSerializer):
    disciplinas = serializers.SerializerMethodField()
    disciplinas_detalle = serializers.SerializerMethodField()

    class Meta:
        model = Plan
        fields = [
            "id",
            "gym",
            "nombre",
            "tipo",
            "precio",
            "max_disciplinas",
            "horario_tipo",
            "es_clase_suelta",
            "duracion_dias",
            "activo",
            "disciplinas",
            "disciplinas_detalle",
        ]

    def get_disciplinas(self, obj):
        return list(obj.plan_disciplinas.values_list("disciplina_id", flat=True))

    def get_disciplinas_detalle(self, obj):
        disciplinas = Disciplina.objects.filter(plan_disciplinas__plan=obj)
        return DisciplinaSerializer(disciplinas, many=True).data
