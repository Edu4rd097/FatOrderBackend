from django.contrib import admin

from .models import Asistencia


@admin.register(Asistencia)
class AsistenciaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "gym", "clase", "fecha_hora", "metodo", "estaba_al_corriente")
    list_filter = ("gym", "metodo", "estaba_al_corriente")
    search_fields = ("usuario__username", "usuario__first_name", "usuario__last_name")
