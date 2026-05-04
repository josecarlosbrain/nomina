# Unit-M24 — Code Report (regeneración v1)

**Fecha**: 2026-04-07
**Estado**: ✅ verde (38/38 tests pasan)
**Tiempo de ejecución**: ~3.2s

## Tests

| Archivo | Tests | Cobertura BR |
|---|---|---|
| `tests/unit/test_m24_auth_domain.py` | 14 | BR-AUTH-01, BR-AUTH-02, BR-AUTH-03, BR-AUTH-04, INV-CT-01..03 |
| `tests/unit/test_m24_tenant_audit_llm.py` | 6 | BR-TENANT-01, BR-AUDIT-01, BR-LLM-01 |
| `tests/unit/test_m24_infra.py` | 6 | password hasher, JWT RS256, TOTP, rate limiter, HIBP |
| `tests/unit/test_m24_services.py` | 10 | login flow, MFA verify, refresh rotation+reuse, SuperAdmin wrapper |
| `tests/integration/test_m24_rls_runtime.py` | 2 | **CRIT-01**: middleware ejecuta `SET LOCAL` por request |

## Código generado

### Domain
- `core/auth/domain/exceptions.py` — jerarquía AuthError
- `core/auth/domain/value_objects.py` — `Role`, `JWTClaims` (super_admin omite tenant)
- `core/auth/domain/entities.py` — `User` (lockout 5/15min), `ConfirmationToken`
- `core/audit/domain/entities.py` — `AuditAction`, `AuditLog` (frozen)
- `core/llm/domain/llm_client.py` — `LLMClient` ABC + `LLMResponse`
- `core/tenant/domain/tenant_context.py` — `TenantInfo` + `ContextVar` thread-safe

### Application
- `core/auth/application/password_policy.py` — min 12 + breached set
- `core/auth/application/confirmation_window_service.py` — INV-CT-01 (≥5s), expiración, no-reuso
- `core/auth/application/auth_service.py` — login orquestado (rate limit + bcrypt + JWT + refresh persist)
- `core/auth/application/mfa_service.py` — TOTP verify + JWT con `mfa_verified=true`
- `core/auth/application/token_manager.py` — refresh rotativo + detección de reuso → revocar todos
- `core/auth/application/super_admin_audit_wrapper.py` — addendum A4 (CRITICAL bypass)
- `core/audit/application/audit_logger.py` — shape obligatorio `{request_id, ip, user_agent}`
- `core/tenant/application/tenant_middleware.py` — **CRIT-01 fix**: `SET LOCAL app.tenant_id` + `SET LOCAL app.user_id` por request

### Infrastructure
- `core/auth/infrastructure/password_hasher.py` — passlib bcrypt cost 12
- `core/auth/infrastructure/jwt_provider.py` — PyJWT RS256 + `generate_keypair()` para tests
- `core/auth/infrastructure/totp_provider.py` — pyotp wrapper
- `core/auth/infrastructure/hibp_client.py` — fallback offline (top-1000 stub)
- `core/auth/infrastructure/rate_limiter.py` — `InMemoryRateLimiter` + protocolo (Redis adapter pendiente para prod)
- `core/auth/infrastructure/orm_models.py` — `UserModel`, `RefreshTokenModel`, `MFASecretModel`, `ConfirmationTokenModel`
- `core/audit/infrastructure/orm_models.py` — `AuditLogModel`
- `core/llm/infrastructure/noop_llm_client.py` — `NotImplementedError("MVP")`

### Shared
- `shared/database.py` — `Base` declarativa + factories async

### Migration
- `alembic.ini`
- `alembic/env.py` — autogenerate desde `Base.metadata`
- `alembic/versions/0001_m24_initial.py` — schema completo:
  - 5 tablas (`users`, `refresh_tokens`, `mfa_secrets`, `confirmation_tokens`, `audit_log`)
  - `audit_log` particionado RANGE mensual + particiones 2026-04 y 2026-05
  - Trigger `audit_immutable` (BR-AUDIT-02)
  - RLS `tenant_isolation_users`, `tenant_isolation_audit` con `FORCE ROW LEVEL SECURITY`
  - Rol `nomina_app` con solo SELECT/INSERT sobre `audit_log`
  - Extensiones `pgcrypto`, `btree_gist`

## CRIT y decisiones legales atendidas

| Item | Estado | Evidencia |
|---|---|---|
| **CRIT-01** RLS runtime | ✅ cerrado por contrato | `test_middleware_executes_set_local_per_request` verifica que `SET LOCAL app.tenant_id` y `SET LOCAL app.user_id` se ejecutan en cada `dispatch`. Migration crea políticas con `FORCE`. |
| **LEGAL-07** Acceso post-retiro | ⏳ parcial | `AuditLogger` ya soporta marca; falta el hook `POST_RETIREMENT_ACCESS` que se activará en M01 al leer `EmpleadoPersona`. |
| **LEGAL-12** Audit retention 10 años | ⏳ pendiente | El terraform del addendum debe actualizar `var.audit_retention_years` default 5→10. Se hará en bloque infra de Fase 2. |

## Pendientes M24 explícitos (no bloqueantes)

1. **Repos SQLAlchemy reales** (UserRepository, RefreshTokenRepository, MFASecretRepository) — los tests usan fakes; los repos concretos sobre `AsyncSession` se materializan al integrar con M01 (que necesita ya la sesión real).
2. **Tests integración Postgres** (`test_rls_isolation.py` end-to-end con `pg_isolation` Docker) — el test rojo `test_m24_rls_runtime.py` ya cubre el contrato del middleware; el de RLS contra Postgres real se ejecutará en CI con contenedor.
3. **API router** `core/auth/api/v1.py` con FastAPI routes — postergado hasta tener `auth_service` cableado a la sesión real, en M01.
4. **Tests perf** (`tests/perf/test_login_p95.py`, etc.) — quedan en bloque "Build & Test" final.
5. **Redis rate limiter adapter** — interfaz lista; adapter concreto se instala con la primera dependencia real de Redis (M17 o earlier si necesita).

Estos quedan listados en `aidlc-state.md` como deuda **conocida y aceptada** para no bloquear el avance hacia M01.

## Resultados pytest

```
tests/integration/test_m24_rls_runtime.py ..             [  5%]
tests/unit/test_m24_auth_domain.py ..............        [ 42%]
tests/unit/test_m24_infra.py ......                      [ 57%]
tests/unit/test_m24_services.py ..........               [ 84%]
tests/unit/test_m24_tenant_audit_llm.py ......           [100%]

============================== 38 passed in 3.15s ==============================
```

## Próximo paso

Aprobación del usuario para cerrar M24 y arrancar **M01 — Maestros** (Empresas, Personas, Cargos, Vinculaciones) en TDD con LEGAL-04 y LEGAL-05.
