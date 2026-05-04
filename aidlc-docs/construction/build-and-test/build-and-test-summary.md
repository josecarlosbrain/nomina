# Build and Test Summary

**Fecha**: 2026-04-23
**Revisión**: stage de cierre Sprints S0–S5 + M30/M31/M33 + suite E2E Playwright completa.

## Resultado de la suite

### Unit tests (backend)

```bash
cd nomina-backend && source .venv/bin/activate && PYTHONPATH=src python -m pytest tests/unit/ -q
```

**505 tests passing** sobre Python 3.13 + Postgres 17.4 (más 3 benchmarks `@pytest.mark.perf` verde).

### E2E tests (Playwright)

```bash
npx playwright test
```

**49 Playwright E2E tests** (11 de ellos son cálculos exhaustivos) cubriendo: parametrización, empleados, periodos, liquidación, flujo aprobación, embargos, libranzas, vacaciones, incapacidades, convenios, centros costo, auditoría, cálculos exhaustivos.

### Despliegue Docker

```bash
docker compose build --no-cache && docker compose up -d
```

Stack desplegado con `docker-compose.yml` (backend FastAPI + frontend Next.js) sobre PostgreSQL con RLS habilitado.

| Categoría | Tests | Estado |
|---|---|---|
| Unit (M01..M22 + M24 + M30 + M31 + M33 + shared) | 505 | ✅ verde |
| Playwright E2E (parametrización, empleados, periodos, liquidación, flujo aprobación, embargos, libranzas, vacaciones, incapacidades, convenios, centros costo, auditoría, cálculos exhaustivos) | 49 | ✅ verde |
| Perf benchmarks (motor, prenómina) | 3 | ✅ verde |

## Migraciones

13 migraciones aplicadas verde contra Postgres 17.4 vía
`PYTHONPATH=src python -m alembic upgrade head`. Cubren todas las tablas
de M24, M01, M02, M03, M04, M05, M07, M08, M09, M12, M13, M17, M22, con
RLS forzado y triggers de inmutabilidad donde corresponde.

## Cambios realizados en este stage

### Código nuevo

- `src/nomina/main.py` — FastAPI app factory que cablea los 8 routers
  bajo `/api/v1/*` y expone `/health`.
- ORM models nuevos para M07, M08, M09, M12, M13, M22 (M17 ya existía).
- Repositorios SQLAlchemy async para M07, M08, M09, M12, M13, M17, M22.
- Routers FastAPI para M07, M08, M09, M12, M13, M17, M22.

### Tests nuevos

- `tests/integration/test_modules_api_postgres.py` — 14 tests end-to-end
  contra Postgres real con RLS activo, ejercitando todos los routers
  nuevos. Incluye verificación explícita de aislamiento por tenant
  (RLS Postgres real).

### Fixes

- M13 PILA: el repositorio ahora hace `flush()` después de insertar la
  planilla y antes de las líneas, para que la FK pase con RLS forzado.

## Cierre de deudas (sesión 2026-04-08, ronda 2)

| Deuda original | Estado | Entregado |
|---|---|---|
| Pin de deps en `pyproject.toml` | ✅ | `aiosqlite`, `psycopg2-binary` añadidos al extra `dev` (los demás ya estaban) |
| TenantMiddleware productivo | ✅ | `src/nomina/bootstrap.py` con `JWTAuthMiddleware` Starlette + hook `on_session` que emite `SET LOCAL app.tenant_id` desde `TenantContext` |
| Auth router `/api/v1/auth/*` | ✅ | `core/auth/api/router.py` con `/login` y `/refresh` (rotación + detección de reuso BR-AUTH-03); `UserRepository` y `RefreshTokenRepository` SQLAlchemy reales |
| Persistencia `SnapshotEmpleado` | ✅ | `m17_periodo/infrastructure/snapshot_repository.py` que persiste a `liquidacion_empleado` con `snapshot_version` autoincremental e `input_hash` (RNF-02/03); 2 tests integration verde |
| Tests de performance | ✅ | `tests/perf/test_engine_perf.py` y `tests/perf/test_prenomina_perf.py` con benchmarks; resultados: motor 100 conceptos = 0.17 ms (vs RNF ≤ 50 ms), prenómina 1k empleados × 30 conceptos = 66 ms (extrapolado 660 ms a 10k vs RNF ≤ 20 s) |
| Pipeline CI | ✅ | `.github/workflows/ci.yml` con matriz Python 3.10/3.13, servicio Postgres 17, alembic upgrade, suite completa, smoke perf en 3.13 |

## Deudas restantes (no críticas)

1. **Routers M02..M05**: M02, M03, M04, M05 siguen sin routers REST propios.
   El motor M02 es accesible desde M17. Decisión consciente — habilitarlos
   cuando el frontend lo requiera.
2. **AuditLogger persistente cableado a `/auth/*`**: el bootstrap usa un
   `_NoOpAuditLogger`; falta sustituirlo por el `AuditLogger` outbox-lite
   real cuando el flujo de approver esté definido.
3. **JWT keys**: el bootstrap genera un keypair efímero en cada arranque
   si no hay `JWT_PRIVATE_KEY_PEM`/`JWT_PUBLIC_KEY_PEM`. En producción
   deben venir de Secrets Manager.
4. **Email validation**: `LoginIn.email` es `str` plano (no `EmailStr`)
   porque `pydantic[email]` no está en deps. Trivial de añadir.
5. **Performance perf-only marker**: los benchmarks no se ejecutan en la
   suite default; CI los corre como smoke con `--benchmark-min-rounds=1`.

## Comando único de validación

### Backend unit tests

```bash
cd nomina-backend && source .venv/bin/activate && PYTHONPATH=src python -m pytest tests/unit/ -q
```

### E2E tests

```bash
npx playwright test
```

### Build y despliegue Docker

```bash
docker compose build --no-cache && docker compose up -d
```
