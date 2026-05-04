"""TenantMiddleware — CRIT-01 fix.

En CADA request: decodifica JWT, valida usuario, ejecuta SET LOCAL para
postgres-RLS y publica TenantContext. Sin esto, RLS queda silenciosamente
desactivado.
"""
from __future__ import annotations

from uuid import UUID

from ..domain.tenant_context import TenantContext, TenantInfo


class _Json401:
    def __init__(self, detail: str):
        self.status_code = 401
        self.body = {"detail": detail}


class TenantMiddleware:
    def __init__(self, app, jwt_provider, user_repo, session_factory) -> None:
        self.app = app
        self.jwt_provider = jwt_provider
        self.user_repo = user_repo
        self.session_factory = session_factory

    async def dispatch(self, request, call_next):
        auth = request.headers.get("authorization") or request.headers.get("Authorization")
        if not auth or not auth.lower().startswith("bearer "):
            return _Json401("missing bearer token")
        token = auth.split(" ", 1)[1]

        try:
            claims = self.jwt_provider.decode(token)
        except (ValueError, KeyError, Exception) as exc:
            import logging
            logging.getLogger("nomina.auth").warning("JWT decode failed: %s", exc)
            return _Json401("invalid token")

        sub = claims.get("sub")
        tenant_id = claims.get("tenant_id")
        rol = claims.get("rol")
        mfa_verified = bool(claims.get("mfa_verified"))

        user = await self.user_repo.get(sub)
        if user is None or not user.activo:
            return _Json401("user inactive")
        if rol != "SUPER_ADMIN" and not tenant_id:
            return _Json401("missing tenant_id for non super admin")

        # CRIT-01: SET LOCAL en cada request, dentro de la sesión activa
        from sqlalchemy import text as sa_text
        session = self.session_factory()
        sentinel = "00000000-0000-0000-0000-000000000000"
        await session.execute(sa_text("SET LOCAL app.tenant_id = :tid"), {"tid": str(tenant_id or sentinel)})
        await session.execute(sa_text("SET LOCAL app.user_id = :uid"), {"uid": str(sub)})

        try:
            TenantContext.set(
                TenantInfo(
                    tenant_id=UUID(tenant_id) if tenant_id else None,
                    user_id=UUID(sub),
                    rol=rol,
                    mfa_verified=mfa_verified,
                )
            )
            response = await call_next(request)
        finally:
            TenantContext.reset()
        return response
