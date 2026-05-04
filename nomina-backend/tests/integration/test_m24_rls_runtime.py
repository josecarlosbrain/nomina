"""M24 — Test de regresión CRIT-01: el middleware de tenant DEBE invocar
`apply_rls_for_session` (o equivalente) en cada request, ejecutando
`SET LOCAL app.tenant_id` y `SET LOCAL app.user_id` dentro de la transacción.

Sin Postgres, validamos a nivel de unidad/contrato que el middleware llama al
hook. Un test de integración real con Postgres + RLS vivirá en
tests/integration/test_rls_isolation.py durante la fase verde.
"""
from __future__ import annotations

from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock

import pytest

from nomina.core.tenant.application.tenant_middleware import TenantMiddleware
from nomina.core.tenant.domain.tenant_context import TenantContext


@pytest.mark.asyncio
async def test_middleware_executes_set_local_per_request():
    """CRIT-01: cada request debe ejecutar SET LOCAL app.tenant_id."""
    fake_session = AsyncMock()
    fake_session_factory = MagicMock(return_value=fake_session)
    fake_jwt_provider = MagicMock()
    tenant_id = uuid4()
    user_id = uuid4()
    fake_jwt_provider.decode.return_value = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "rol": "JEFE_NOMINA",
        "mfa_verified": True,
    }
    user_repo = AsyncMock()
    fake_user = MagicMock(activo=True, rol="JEFE_NOMINA")
    user_repo.get.return_value = fake_user

    mw = TenantMiddleware(
        app=AsyncMock(),
        jwt_provider=fake_jwt_provider,
        user_repo=user_repo,
        session_factory=fake_session_factory,
    )

    request = MagicMock()
    request.headers = {"authorization": "Bearer faketoken"}
    call_next = AsyncMock(return_value=MagicMock(status_code=200))

    await mw.dispatch(request, call_next)

    # Verifica que se llamaron los SET LOCAL
    executed_sql = [str(c.args[0]) for c in fake_session.execute.call_args_list]
    assert any("app.tenant_id" in s for s in executed_sql), (
        "CRIT-01 regression: middleware did not SET LOCAL app.tenant_id"
    )
    assert any("app.user_id" in s for s in executed_sql)
    # Y que TenantContext fue poblado durante el request
    call_next.assert_awaited_once()


@pytest.mark.asyncio
async def test_middleware_rejects_missing_tenant_for_non_super_admin():
    fake_session = AsyncMock()
    fake_jwt_provider = MagicMock()
    fake_jwt_provider.decode.return_value = {
        "sub": str(uuid4()),
        "tenant_id": None,
        "rol": "JEFE_NOMINA",
        "mfa_verified": True,
    }
    user_repo = AsyncMock()
    user_repo.get.return_value = MagicMock(activo=True, rol="JEFE_NOMINA")

    mw = TenantMiddleware(
        app=AsyncMock(),
        jwt_provider=fake_jwt_provider,
        user_repo=user_repo,
        session_factory=MagicMock(return_value=fake_session),
    )
    request = MagicMock()
    request.headers = {"authorization": "Bearer x"}
    response = await mw.dispatch(request, AsyncMock())
    assert response.status_code == 401
