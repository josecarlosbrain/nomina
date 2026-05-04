# Integration Test Instructions

## E2E Tests con Playwright

### Pre-requisitos

1. Docker stack levantado: `docker compose build --no-cache && docker compose up -d`
2. PostgreSQL con RLS habilitado (provisto por docker-compose.yml)
3. Node.js con Playwright instalado

### Ejecución

```bash
npx playwright test
```

Ejecutar desde la raíz del proyecto (`nomina/`).

### Cobertura

**49 Playwright E2E tests** (11 de cálculos exhaustivos) cubriendo los siguientes flujos:

| Área funcional | Cobertura |
|---|---|
| Parametrización | CRUD de parámetros normativos, SMLMV, UVT |
| Empleados | Creación, edición, validación cédula, historial cargo |
| Periodos | Apertura, transiciones ABIERTO→PRE_NOMINA→APROBADO→CERRADO |
| Liquidación | Cálculo de nómina, desprendibles, XML DIAN |
| Flujo aprobación | Workflow de aprobación multi-nivel |
| Embargos | Creación, cuotas, categorías judiciales |
| Libranzas | Operadoras, cuotas, descuentos en nómina |
| Vacaciones | Saldo, solicitud, aprobación, días hábiles |
| Incapacidades | Tramos EG/AT/MAT/PAT, liquidación por responsable |
| Convenios | CRUD convenios, suscripciones de empleados |
| Centros de costo | CRUD centros, asignación porcentual a empleados |
| Auditoría | Registro de acciones, trazabilidad |
| Cálculos exhaustivos | 11 tests de cálculos numéricos detallados |

---

## Integration Tests Backend (legacy)

### Pre-requisitos

1. Postgres local con DB `nomina` y `alembic upgrade head` aplicado.
2. Variable de entorno `DATABASE_URL` (default: `postgresql+asyncpg://nomina:nomina@localhost:5432/nomina`).

### Ejecución

```bash
PYTHONPATH=src DATABASE_URL='postgresql+asyncpg://nomina:nomina@localhost:5432/nomina' \
  python -m pytest tests/integration -q
```

### Cobertura backend integration

| Archivo | Tests | Cubre |
|---|---|---|
| `tests/integration/test_m24_rls_runtime.py` | 2 | TenantMiddleware ejecuta `SET LOCAL app.tenant_id` por request; rechaza ausencia de tenant para no SUPER_ADMIN |
| `tests/integration/test_m01_persona_stack.py` | 6 | Stack vertical M01 (FastAPI → Repo → SQLite in-memory): create/get/list, duplicado 409, cédula inválida 422, aislamiento por tenant, header X-Tenant-Id requerido |
| `tests/integration/test_modules_api_postgres.py` | 14 | End-to-end **contra Postgres real con RLS activo** sobre `create_app(session_factory)` para todos los routers nuevos |

## Patrón de testing con RLS real

Cada cliente HTTP de prueba se construye con un hook `on_session` que ejecuta
`SET LOCAL app.tenant_id = '<uuid>'` al inicio de la sesión. Esto activa las
políticas RLS de todas las migraciones, garantizando que los tests son
representativos del comportamiento productivo.

```python
async def _on_session(s):
    await s.execute(text(f"SET LOCAL app.tenant_id = '{tenant_id}'"))
    yield s

app = create_app(session_factory, on_session=_on_session)
```
