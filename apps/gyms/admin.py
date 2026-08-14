from django.contrib import admin

from .models import Disciplina, Gym, Plan, PlanDisciplina


class PlanDisciplinaInline(admin.TabularInline):
    model = PlanDisciplina
    extra = 1


@admin.register(Gym)
class GymAdmin(admin.ModelAdmin):
    list_display = ("nombre", "telefono", "modo_atraso", "activo")
    list_filter = ("activo", "modo_atraso")
    search_fields = ("nombre",)


@admin.register(Disciplina)
class DisciplinaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "gym", "activa")
    list_filter = ("gym", "activa")
    search_fields = ("nombre",)


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ("nombre", "gym", "tipo", "precio", "horario_tipo", "activo")
    list_filter = ("gym", "tipo", "horario_tipo", "activo")
    search_fields = ("nombre",)
    inlines = [PlanDisciplinaInline]
