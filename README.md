# Scorpion Combat — Backend (Django)

API REST para la app de gestión de gimnasio Scorpion Combat. Implementa las
secciones 3, 6, 7 y 8 de la especificación: usuarios/roles, gyms, planes y
disciplinas, suscripciones, pagos (con recibo PDF), clases de horario fijo
(**sin sistema de reservas**, por instrucción explícita), asistencia por QR,
niveles/grados/fighter-score y notificaciones.

## Requisitos

- Python 3.11+
- (Opcional) Redis, si se quiere usar Celery en modo no-eager para tareas
  programadas (recordatorios de pago, avisos de clase).

## Instalación

```bash
cd backend
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # y ajusta valores si hace falta

python manage.py migrate
python manage.py seed_demo      # crea datos y usuarios de prueba
python manage.py runserver 0.0.0.0:8000
```

Usuarios de prueba creados por `seed_demo`:

| Usuario  | Password    | Rol    |
|----------|-------------|--------|
| admin    | admin1234   | admin (superuser) |
| coach1   | coach1234   | coach  |
| alumno1  | alumno1234  | alumno |

## Documentación de la API

Con el servidor corriendo:

- Swagger UI: http://localhost:8000/api/docs/
- Redoc: http://localhost:8000/api/redoc/
- Schema OpenAPI: http://localhost:8000/api/schema/
- Django Admin: http://localhost:8000/admin/

## Endpoints principales

| Recurso | Endpoint |
|---|---|
| Login (JWT) | `POST /api/accounts/login/` |
| Refresh token | `POST /api/accounts/login/refresh/` |
| Registro de alumno | `POST /api/accounts/registro/` |
| Mi perfil | `GET/PATCH /api/accounts/me/` |
| Mi código QR | `GET /api/accounts/me/qr/` |
| Alumnos sin pago | `GET /api/accounts/usuarios/sin_pago/` |
| Gyms / Disciplinas / Planes | `/api/gyms/gyms/`, `/api/gyms/disciplinas/`, `/api/gyms/planes/` |
| Mi suscripción actual | `GET /api/subscriptions/suscripciones/actual/` |
| Pagar mensualidad | `POST /api/payments/pagos/pagar/` |
| Validar transferencia (admin) | `POST /api/payments/pagos/{id}/validar/` |
| Pagos pendientes (admin) | `GET /api/payments/pagos/pendientes/` |
| Clases (catálogo) | `/api/classes/clases/` |
| Mis clases (alumno) | `GET /api/classes/clases/mis_clases/` |
| Clases de hoy (coach) | `GET /api/classes/clases/hoy/` |
| Check-in por QR | `POST /api/attendance/asistencias/checkin/` |
| Mi nivel (alumno) | `GET /api/progress/mi-nivel/` |
| Grados / Evaluaciones / Competencias | `/api/progress/grados/`, `/api/progress/evaluaciones/`, `/api/progress/competencias/` |
| Notificaciones | `/api/notifications/notificaciones/` |
| Crear aviso (coach/admin) | `POST /api/notifications/notificaciones/crear_aviso/` |

## Notas de diseño

- **Multi-tenant**: todas las tablas cuelgan de `gym_id`, listo para escalar
  a más de un gimnasio sin duplicar backend (spec 8.4).
- **Roles como tabla de relación** (`RolUsuario`), no como campo fijo del
  usuario — permite que un mismo usuario sea alumno y coach a la vez.
- **Sin reservas de clases**: por instrucción del cliente, se eliminó
  `reservas_clase` del modelo de datos original. El alumno ve en
  "Mis clases" el calendario fijo filtrado por su plan, y el control real
  se hace vía `asistencias` (check-in QR).
- **Pagos con tarjeta**: en este scaffold se simula la confirmación
  automática de la pasarela. El punto de integración con Stripe/Mercado
  Pago está señalado en `apps/payments/views.py` (`PagoViewSet.pagar`).
- **Recibo PDF**: se genera con ReportLab (sin dependencias nativas del
  sistema) y se guarda en `media/recibos/`.
- **Notificaciones push**: el modelo y los endpoints están listos; falta
  conectar Firebase Cloud Messaging (`FCM_SERVER_KEY` en `.env`) y las
  tareas programadas de Celery Beat para los recordatorios automáticos
  (5 días/1 día antes del vencimiento, 15/10 min antes de clase).

## Producción

Para SQL Server / PostgreSQL, reemplaza el bloque `DATABASES` en
`config/settings.py` (ya viene comentado con el ejemplo de PostgreSQL) y
usa Gunicorn detrás de Nginx/IIS. Recuerda cambiar `DJANGO_SECRET_KEY`,
`DJANGO_DEBUG=False` y configurar `DJANGO_ALLOWED_HOSTS`.
