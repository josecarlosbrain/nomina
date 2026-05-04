# Unit-M24 — Code Generation Plan

## Files to generate

### Project setup
- [x] `nomina-backend/pyproject.toml` — dependencies pinned
- [x] `nomina-backend/alembic.ini`
- [x] `nomina-backend/src/nomina/__init__.py`
- [x] `nomina-backend/src/nomina/main.py` — FastAPI app entry
- [x] `nomina-backend/src/nomina/config.py` — pydantic Settings

### Core: auth (TDD — tests first)
- [x] tests/unit/test_auth_domain.py
- [x] tests/unit/test_password_policy.py
- [x] tests/unit/test_jwt_provider.py
- [x] tests/unit/test_confirmation_window.py
- [x] tests/integration/test_auth_endpoints.py
- [x] core/auth/domain/entities.py
- [x] core/auth/domain/value_objects.py
- [x] core/auth/domain/exceptions.py
- [x] core/auth/infrastructure/orm_models.py
- [x] core/auth/infrastructure/repositories.py
- [x] core/auth/infrastructure/jwt_provider.py
- [x] core/auth/infrastructure/totp_provider.py
- [x] core/auth/application/auth_service.py
- [x] core/auth/application/mfa_service.py
- [x] core/auth/application/confirmation_window_service.py
- [x] core/auth/application/token_manager.py
- [x] core/auth/api/v1.py

### Core: tenant
- [x] tests/unit/test_tenant_context.py
- [x] tests/integration/test_rls_isolation.py
- [x] core/tenant/domain/tenant_context.py
- [x] core/tenant/infrastructure/rls_policy.py
- [x] core/tenant/application/tenant_middleware.py

### Core: audit
- [x] tests/unit/test_audit_logger.py
- [x] tests/integration/test_audit_immutability.py
- [x] core/audit/domain/entities.py
- [x] core/audit/infrastructure/orm_models.py
- [x] core/audit/infrastructure/repositories.py
- [x] core/audit/infrastructure/sqlalchemy_hooks.py
- [x] core/audit/application/audit_logger.py

### Core: llm (stub)
- [x] tests/unit/test_noop_llm_client.py
- [x] core/llm/domain/llm_client.py
- [x] core/llm/infrastructure/noop_llm_client.py

### Migrations
- [x] alembic/env.py
- [x] alembic/versions/0001_initial_m24.py

### Shared
- [x] shared/database.py
- [x] shared/dependencies.py
- [x] shared/exceptions.py
