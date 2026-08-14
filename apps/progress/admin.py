from django.contrib import admin

from .models import Competencia, EvaluacionCoach, Grado


@admin.register(Grado)
class GradoAdmin(admin.ModelAdmin):
    list_display = ("usuario", "disciplina", "nivel", "grados_intermedios", "fecha_obtencion", "otorgado_por")
    list_filter = ("disciplina", "nivel")
    search_fields = ("usuario__username", "usuario__first_name", "usuario__last_name")


@admin.register(EvaluacionCoach)
class EvaluacionCoachAdmin(admin.ModelAdmin):
    list_display = ("usuario", "coach", "fecha", "tecnica", "condicion_fisica", "sparring")
    list_filter = ("fecha",)
    search_fields = ("usuario__username", "coach__username")


@admin.register(Competencia)
class CompetenciaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "nombre_competencia", "fecha", "resultado")
    search_fields = ("usuario__username", "nombre_competencia")
