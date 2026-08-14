from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import RolUsuario

Usuario = get_user_model()


class RolUsuarioSerializer(serializers.ModelSerializer):
    gym_nombre = serializers.CharField(source="gym.nombre", read_only=True)

    class Meta:
        model = RolUsuario
        fields = ["id", "usuario", "gym", "gym_nombre", "rol", "activo", "creado_en"]
        read_only_fields = ["creado_en"]


class UsuarioSerializer(serializers.ModelSerializer):
    """Serializer completo — usado para 'mi perfil' y vistas de coach/admin."""

    roles = RolUsuarioSerializer(many=True, read_only=True)
    nombre_completo = serializers.SerializerMethodField()

    class Meta:
        model = Usuario
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "nombre_completo",
            "telefono",
            "apodo",
            "fecha_nacimiento",
            "peso_kg",
            "estatura_cm",
            "foto_url",
            "qr_code",
            "is_active",
            "date_joined",
            "roles",
        ]
        read_only_fields = ["qr_code", "date_joined", "is_active"]

    def get_nombre_completo(self, obj):
        return obj.get_full_name() or obj.username


class UsuarioPerfilUpdateSerializer(serializers.ModelSerializer):
    """Lo que el propio alumno/coach puede editar de su perfil."""

    class Meta:
        model = Usuario
        fields = [
            "first_name",
            "last_name",
            "email",
            "telefono",
            "apodo",
            "fecha_nacimiento",
            "peso_kg",
            "estatura_cm",
            "foto_url",
        ]


class RegistroUsuarioSerializer(serializers.ModelSerializer):
    """Alta de un nuevo alumno (usada por admin/recepcion o auto-registro)."""

    password = serializers.CharField(write_only=True, validators=[validate_password])
    gym_id = serializers.IntegerField(write_only=True)
    rol = serializers.ChoiceField(
        choices=RolUsuario.ROL_CHOICES, write_only=True, default=RolUsuario.ALUMNO
    )

    class Meta:
        model = Usuario
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "telefono",
            "fecha_nacimiento",
            "password",
            "gym_id",
            "rol",
        ]

    def create(self, validated_data):
        gym_id = validated_data.pop("gym_id")
        rol = validated_data.pop("rol")
        password = validated_data.pop("password")
        usuario = Usuario(**validated_data)
        usuario.set_password(password)
        usuario.save()
        RolUsuario.objects.create(usuario=usuario, gym_id=gym_id, rol=rol)
        return usuario


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Login que además regresa el usuario y sus roles, para que el frontend
    (Angular o Android) sepa a qué pantallas navegar (spec 9.3)."""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        token["roles"] = list(user.roles.filter(activo=True).values_list("rol", flat=True))
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["usuario"] = UsuarioSerializer(self.user).data
        return data
