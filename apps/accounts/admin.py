from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import RolUsuario, Usuario


class RolUsuarioInline(admin.TabularInline):
    model = RolUsuario
    extra = 1


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    inlines = [RolUsuarioInline]
    list_display = ("username", "first_name", "last_name", "email", "is_active", "date_joined")
    search_fields = ("username", "first_name", "last_name", "email")
    fieldsets = UserAdmin.fieldsets + (
        (
            "Datos Scorpion Combat",
            {
                "fields": (
                    "telefono",
                    "apodo",
                    "fecha_nacimiento",
                    "peso_kg",
                    "estatura_cm",
                    "foto_url",
                    "qr_code",
                )
            },
        ),
    )
    readonly_fields = UserAdmin.readonly_fields + ("qr_code",) if hasattr(UserAdmin, "readonly_fields") else ("qr_code",)


@admin.register(RolUsuario)
class RolUsuarioAdmin(admin.ModelAdmin):
    list_display = ("usuario", "gym", "rol", "activo", "creado_en")
    list_filter = ("rol", "activo", "gym")
    search_fields = ("usuario__username", "usuario__first_name", "usuario__last_name")
