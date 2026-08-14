from django.contrib import admin

from .models import Notificacion


@admin.register(Notificacion)
class NotificacionAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "gym", "destinatario_usuario", "fecha_envio", "leida")
    list_filter = ("tipo", "gym", "leida")
    search_fields = ("titulo", "mensaje")
