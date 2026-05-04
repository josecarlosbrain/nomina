# Nomina Backend

API de nómina construida con FastAPI + SQLAlchemy async + PostgreSQL + Alembic.

## Requisitos

- Python 3.10+
- PostgreSQL (por defecto: `localhost:5432`, db `nomina`, user `nomina`, pass `nomina`)

## Instalación local

```bash
cd nomina-backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/pip install python-multipart
```

## Variables de entorno

- `DATABASE_URL` (default):
  `postgresql+asyncpg://nomina:nomina@localhost:5432/nomina`
- `AUTH_REQUIRED`:
  `1` exige Bearer token en rutas protegidas, `0` lo desactiva para desarrollo.
- `CORS_ORIGINS`:
  lista separada por comas (default incluye `http://localhost:3000` y `http://localhost:3001`).

## Migraciones

```bash
cd nomina-backend
AUTH_REQUIRED=0 DATABASE_URL=postgresql+asyncpg://nomina:nomina@localhost:5432/nomina .venv/bin/alembic upgrade head
```

## Seed de usuario administrador

```bash
cd nomina-backend
DATABASE_URL=postgresql+asyncpg://nomina:nomina@localhost:5432/nomina .venv/bin/python -m scripts.seed_admin
```

Credenciales por defecto del seed:

- email: `admin@nomina.local`
- password: `Admin123!`

## Ejecutar API

```bash
cd nomina-backend
AUTH_REQUIRED=0 DATABASE_URL=postgresql+asyncpg://nomina:nomina@localhost:5432/nomina .venv/bin/uvicorn nomina.bootstrap:app --factory --host 127.0.0.1 --port 8765
```

Healthcheck:

```bash
curl http://127.0.0.1:8765/health
```

Respuesta esperada:

```json
{"status":"ok"}
```

## Tests

Unit tests:

```bash
cd nomina-backend
.venv/bin/pytest tests/unit -q
```

## API Vacaciones (M08)

Crear solicitud:

```bash
curl -X POST http://127.0.0.1:8765/api/v1/vacaciones/solicitudes \
  -H "content-type: application/json" \
  -H "X-Tenant-Id: <tenant-id>" \
  -d '{
    "vinculacion_id":"<vinculacion-id>",
    "fecha_inicio":"2026-07-06",
    "fecha_fin":"2026-07-10",
    "fecha_pago":"2026-07-31"
  }'
```

`dias_habiles` se calcula automáticamente con `fecha_inicio` y `fecha_fin`.

## API Tipos de nómina (M05)

Crear tipo:

```bash
curl -X POST http://127.0.0.1:8765/api/v1/config/tipos-nomina \
  -H "content-type: application/json" \
  -H "X-Tenant-Id: <tenant-id>" \
  -d '{
    "nombre":"Nómina administrativa",
    "periodicidad":"MENSUAL"
  }'
```

- `codigo` no se envía en el payload.
- El backend asigna el código automáticamente con formato `TN-0001`, `TN-0002`, etc.

## Notas

- El backend usa hashing de contraseñas con `bcrypt`.
- Si cambias dependencias o entorno de Python, vuelve a crear `.venv` para evitar incompatibilidades locales.
