"""
Comando de management para poblar datos de demostracion:
    python manage.py seed_demo

Crea: un gym, 2 disciplinas, 1 plan, 1 clase, y 3 usuarios de prueba
(admin / coach1 / alumno1) con sus roles correspondientes.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from apps.accounts.models import RolUsuario
from apps.classes.models import Clase
from apps.gyms.models import Disciplina, Gym, Plan, PlanDisciplina

Usuario = get_user_model()


class Command(BaseCommand):
    help = "Crea datos de demostracion (gym, disciplinas, plan, clase, usuarios de prueba)."

    def handle(self, *args, **options):
        gym, _ = Gym.objects.get_or_create(
            nombre="Scorpion Combat Monterrey", defaults={"telefono": "8181234567"}
        )
        bjj, _ = Disciplina.objects.get_or_create(gym=gym, nombre="Jiu Jitsu")
        Disciplina.objects.get_or_create(gym=gym, nombre="Muay Thai")

        plan_basica, _ = Plan.objects.get_or_create(
            gym=gym,
            nombre="Basica",
            defaults={"tipo": "basica", "precio": 800, "max_disciplinas": 1},
        )
        PlanDisciplina.objects.get_or_create(plan=plan_basica, disciplina=bjj)

        Plan.objects.get_or_create(
            gym=gym,
            nombre="Premium",
            defaults={
                "tipo": "premium",
                "precio": 1800,
                "max_disciplinas": 0,
                "horario_tipo": "libre",
            },
        )

        if not Usuario.objects.filter(username="admin").exists():
            admin = Usuario.objects.create_superuser(
                "admin", "admin@scorpion.mx", "admin1234"
            )
            RolUsuario.objects.create(usuario=admin, gym=gym, rol="admin")
            self.stdout.write(self.style.SUCCESS("Usuario admin creado (admin/admin1234)"))

        if not Usuario.objects.filter(username="coach1").exists():
            coach = Usuario.objects.create_user(
                "coach1", password="coach1234", first_name="Carlos", last_name="Cruz"
            )
            RolUsuario.objects.create(usuario=coach, gym=gym, rol="coach")
            Clase.objects.get_or_create(
                gym=gym,
                disciplina=bjj,
                coach=coach,
                dia_semana=2,
                hora_inicio="18:00",
                hora_fin="19:00",
                defaults={"cupo_maximo": 20},
            )
            self.stdout.write(self.style.SUCCESS("Usuario coach1 creado (coach1/coach1234)"))

        if not Usuario.objects.filter(username="alumno1").exists():
            alumno = Usuario.objects.create_user(
                "alumno1", password="alumno1234", first_name="Eduardo", last_name="Perez"
            )
            RolUsuario.objects.create(usuario=alumno, gym=gym, rol="alumno")
            self.stdout.write(
                self.style.SUCCESS(f"Usuario alumno1 creado (alumno1/alumno1234) qr_code={alumno.qr_code}")
            )

        self.stdout.write(self.style.SUCCESS("Seed completado."))
