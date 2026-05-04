# Build Instructions — Sistema de Liquidación de Nómina Colombia

## Stack

- Python 3.10+ (validado en 3.13)
- Postgres 14+ con extensión `btree_gist` (M08, M09 dependen de ella). Validado en Postgres 17.4.
- FastAPI + SQLAlchemy 2.0 async + asyncpg
- Alembic para migraciones
- Tests: pytest + pytest-asyncio

## Layout

```
nomina-backend/
├── pyproject.toml
├── alembic.ini
├── alembic/
│   ├── env.py
│   └── versions/0001_…0013_…
├── src/nomina/
│   ├── main.py                  # FastAPI app factory
│   ├── shared/database.py       # Base + engine helpers
│   ├── core/                    # auth, audit, tenant, llm
│   └── modules/                 # m01..m22
└── tests/
    ├── unit/
    └── integration/
```

## Instalación

```bash
cd nomina-backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
# Dependencias adicionales no declaradas todavía en pyproject.toml:
pip install pyotp pytest-asyncio freezegun aiosqlite httpx psycopg2-binary
```

> **Deuda**: las dependencias `pyotp`, `pytest-asyncio`, `freezegun`, `aiosqlite`,
> `httpx`, `psycopg2-binary` deben moverse a `pyproject.toml` (`[project.optional-dependencies] dev`).

## Provisionar Postgres local

```bash
# Como superuser postgres:
psql -c "CREATE ROLE nomina LOGIN PASSWORD 'nomina'"
psql -c "CREATE DATABASE nomina OWNER nomina"
psql -c "ALTER ROLE nomina CREATEROLE"   # las migraciones crean el role nomina_app
```

`alembic.ini` apunta por defecto a `postgresql+asyncpg://nomina:nomina@localhost:5432/nomina`.
Para otra URL exporta `DATABASE_URL=…` y modifica `alembic/env.py` (el cfg replace
`+asyncpg` → sync).

## Migraciones

```bash
PYTHONPATH=src python -m alembic upgrade head
```

Las 13 migraciones (`0001_m24` … `0013_m12`) crean:
- Tablas `users`, `refresh_tokens`, `mfa_secrets`, `confirmation_tokens`,
  `audit_log` particionado (M24)
- M01 maestros, M02 motor, M04 historia, M03 encargos, M05 tipos_nomina
- M17 periodo, M13 PILA, M07 sustitución, M08 vacaciones, M09 incapacidades,
  M22 portal, M12 definitiva + DIAN
- RLS `FORCE` con políticas `tenant_id::text = current_setting('app.tenant_id', true)`
- Triggers de inmutabilidad: `audit_log` (M24), `portal_audit_log` (M22),
  `dian_nomina_electronica` (M12)

## Levantar la API

```bash
PYTHONPATH=src uvicorn nomina.main:create_app --factory --reload
```

> Nota: `create_app` requiere un `session_factory`. Para producción se debe
> envolver en un wrapper local que construya el factory desde `DATABASE_URL`
> y monte `TenantMiddleware` (M24) por encima. Pendiente como deuda.
