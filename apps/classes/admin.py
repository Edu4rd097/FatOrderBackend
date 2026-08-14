from django.contrib import admin

from .models import Clase


@admin.register(Clase)
class ClaseAdmin(admin.ModelAdmin):
    list_display = ("disciplina", "gym", "coach", "dia_semana", "hora_inicio", "hora_fin", "tipo", "activa")
    list_filter = ("gym", "disciplina", "dia_semana", "tipo", "activa")
    search_fields = ("disciplina__nombre", "coach__first_name", "coach__last_name")
