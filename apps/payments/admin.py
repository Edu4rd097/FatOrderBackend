from django.contrib import admin

from .models import Pago


@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "plan", "monto", "metodo", "estado", "fecha_pago")
    list_filter = ("estado", "metodo", "plan")
    search_fields = ("usuario__username", "usuario__first_name", "usuario__last_name", "referencia_pasarela")
    readonly_fields = ("fecha_pago", "recibo_pdf_url")
