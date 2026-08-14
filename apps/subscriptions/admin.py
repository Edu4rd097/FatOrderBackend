from django.contrib import admin

from .models import Suscripcion


@admin.register(Suscripcion)
class SuscripcionAdmin(admin.ModelAdmin):
    list_display = ("usuario", "plan", "fecha_inicio", "fecha_fin", "estado")
    list_filter = ("estado", "plan")
    search_fields = ("usuario__username", "usuario__first_name", "usuario__last_name")
