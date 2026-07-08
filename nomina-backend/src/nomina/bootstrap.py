"""Bootstrap productivo: combina create_app + JWT auth middleware + RLS hook.

Uso:
    uvicorn nomina.bootstrap:app --factory

Variables de entorno:
    DATABASE_URL              postgresql+asyncpg://...
    JWT_PRIVATE_KEY_PEM       (opcional, default: keypair efímero)
    JWT_PUBLIC_KEY_PEM        (opcional, default: keypair efímero)
    AUTH_REQUIRED             "1" para exigir Bearer en todas las rutas (default 1)

Diseño:
- ``JWTAuthMiddleware`` (Starlette) decodifica el Bearer y publica
  ``TenantContext`` antes de invocar el endpoint.
- ``on_session`` lee ``TenantContext.current()`` y emite
  ``SET LOCAL app.tenant_id`` por sesión, activando RLS.
- Rutas exentas de auth: ``/health``, ``/api/v1/auth/login``, ``/api/v1/auth/refresh``.
"""
from __future__ import annotations

import os
from typing import AsyncIterator
from uuid import UUID

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from .api.v1.configuracion_router import (
    create_router as create_config_router,
    get_session_dependency as config_session_dep,
)
from .api.v1.embargos_libranzas_router import (
    create_router as create_embargos_libranzas_router,
    get_session_dependency as embargos_libranzas_session_dep,
)
from .core.auth.api.admin_router import (
    create_router as create_admin_router,
    get_session_dependency as admin_session_dep,
)
from .core.auth.api.rbac_router import (
    create_router as create_rbac_router,
    get_session_dependency as rbac_session_dep,
)
from .core.auth.api.tenant_router import (
    create_router as create_tenant_router,
    get_session_dependency as tenant_session_dep,
)
from .api.v1.admin_general_router import (
    create_router as create_admin_general_router,
    get_session_dependency as admin_general_session_dep,
)
from .modules.m30_convenios.api.router import (
    create_router as create_convenios_router,
    get_session_dependency as convenios_session_dep,
)
from .modules.m31_centros_costo.api.router import (
    create_router as create_centros_costo_router,
    get_session_dependency as centros_costo_session_dep,
)
from .modules.m33_migracion.api.router import (
    create_router as create_migracion_router,
    get_session_dependency as migracion_session_dep,
)
from .modules.m14_dian.api.router import (
    create_router as create_ne_router,
    get_session_dependency as ne_session_dep,
)
from .modules.m14_dian.api.prestaciones_router import (
    create_router as create_prestaciones_router,
    get_session_dependency as prestaciones_session_dep,
)
from .modules.m14_dian.api.dashboard_router import (
    create_router as create_dashboard_router,
    get_session_dependency as dashboard_session_dep,
)
from .core.auth.api.router import (
    create_router as create_auth_router,
    get_session_dependency as auth_session_dep,
)
from .core.auth.infrastructure.jwt_provider import JWTProvider, generate_keypair
from .core.auth.infrastructure.rate_limiter import InMemoryRateLimiter
from .core.audit.application.audit_logger import AuditLogger
from .core.audit.infrastructure.audit_repository import AuditRepository
from .core.tenant.domain.tenant_context import TenantContext, TenantInfo
from .main import create_app

_AUTH_EXEMPT_PATHS = {
    "/health",
    "/api/v1/auth/login",
    "/api/v1/auth/refresh",
    "/docs",
    "/openapi.json",
    "/redoc",
}


class JWTAuthMiddleware(BaseHTTPMiddleware):
    """Decodifica Bearer y publica TenantContext.

    No emite SET LOCAL: eso lo hace el on_session hook por sesión, ya que
    cada request puede abrir varias sesiones a través de Depends.
    """

    def __init__(self, app, jwt_provider: JWTProvider, *, required: bool = True) -> None:
        super().__init__(app)
        self.jwt = jwt_provider
        self.required = required

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if path in _AUTH_EXEMPT_PATHS:
            return await call_next(request)

        auth = request.headers.get("authorization", "")
        if not auth.lower().startswith("bearer "):
            if self.required:
                return JSONResponse({"detail": "missing bearer token"}, status_code=401)
            # Fallback: use X-Tenant-Id header for RLS when auth not required
            fallback_tid = request.headers.get("x-tenant-id")
            if fallback_tid:
                try:
                    TenantContext.set(
                        TenantInfo(
                            tenant_id=UUID(fallback_tid),
                            user_id=UUID("00000000-0000-0000-0000-000000000000"),
                            rol="ADMIN",
                            mfa_verified=False,
                        )
                    )
                    response = await call_next(request)
                    TenantContext.reset()
                    return response
                except Exception:
                    TenantContext.reset()
                    raise
            return await call_next(request)

        token = auth.split(" ", 1)[1]
        try:
            claims = self.jwt.decode(token)
        except (ValueError, KeyError, Exception) as exc:
            import logging
            logging.getLogger("nomina.auth").warning("JWT decode failed: %s", exc)
            return JSONResponse({"detail": "invalid token"}, status_code=401)

        sub = claims.get("sub")
        tenant_id = claims.get("tenant_id")
        rol = claims.get("rol")
        if rol != "SUPER_ADMIN" and not tenant_id:
            return JSONResponse(
                {"detail": "missing tenant_id for non super admin"},
                status_code=401,
            )

        try:
            TenantContext.set(
                TenantInfo(
                    tenant_id=UUID(tenant_id) if tenant_id else None,
                    user_id=UUID(sub),
                    rol=rol,
                    mfa_verified=bool(claims.get("mfa_verified")),
                )
            )
            response = await call_next(request)
        finally:
            TenantContext.reset()
        return response


def _load_jwt_provider() -> JWTProvider:
    priv = os.environ.get("JWT_PRIVATE_KEY_PEM")
    pub = os.environ.get("JWT_PUBLIC_KEY_PEM")
    if not priv or not pub:
        priv, pub = generate_keypair()
    return JWTProvider(private_key=priv, public_key=pub)


def app() -> FastAPI:
    """Factory invocada por ``uvicorn nomina.bootstrap:app --factory``."""
    db_url = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://nomina:nomina@localhost:5432/nomina",
    )
    engine = create_async_engine(db_url, pool_pre_ping=True, pool_size=10, max_overflow=20)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    jwt_provider = _load_jwt_provider()
    rate_limiter = InMemoryRateLimiter()

    # AuditLogger persistente — crea repo por sesión en el auth router override
    class _SessionAuditLogger:
        """Wraps AuditLogger, lazy-creates repo per call using session."""

        def __init__(self, sf: async_sessionmaker) -> None:
            self._sf = sf

        async def log(self, **kwargs) -> None:
            async with self._sf() as s:
                repo = AuditRepository(s)
                logger = AuditLogger(repo)
                await logger.log(**kwargs)
                await s.commit()

    audit_logger = _SessionAuditLogger(session_factory)

    async def _on_session(s: AsyncSession) -> AsyncIterator[AsyncSession]:
        ctx = TenantContext.current()
        if ctx is not None and ctx.tenant_id is not None:
            tid = str(ctx.tenant_id)
            uid = str(ctx.user_id)
            await s.execute(text(f"SET LOCAL app.tenant_id = '{tid}'"))
            await s.execute(text(f"SET LOCAL app.user_id = '{uid}'"))
        yield s

    fastapi_app = create_app(session_factory, on_session=_on_session)

    # Auth router (no requiere tenant context)
    auth_router = create_auth_router(
        jwt_provider=jwt_provider,
        rate_limiter=rate_limiter,
        audit_logger=audit_logger,
    )
    fastapi_app.include_router(auth_router, prefix="/api/v1")

    async def _auth_session_override():
        async with session_factory() as s:
            yield s

    fastapi_app.dependency_overrides[auth_session_dep] = _auth_session_override

    # Router de configuración (parámetros, sindicatos, tipos nómina, conceptos)
    async def _tenant_session_override():
        async with session_factory() as s:
            ctx = TenantContext.current()
            if ctx is not None and ctx.tenant_id is not None:
                tid = str(ctx.tenant_id)
                uid = str(ctx.user_id)
                await s.execute(text(f"SET LOCAL app.tenant_id = '{tid}'"))
                await s.execute(text(f"SET LOCAL app.user_id = '{uid}'"))
            yield s

    fastapi_app.include_router(create_config_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[config_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_admin_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[admin_session_dep] = _auth_session_override

    fastapi_app.include_router(create_rbac_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[rbac_session_dep] = _auth_session_override

    fastapi_app.include_router(create_tenant_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[tenant_session_dep] = _auth_session_override

    fastapi_app.include_router(create_admin_general_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[admin_general_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_embargos_libranzas_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[embargos_libranzas_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_convenios_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[convenios_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_centros_costo_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[centros_costo_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_migracion_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[migracion_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_ne_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[ne_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_prestaciones_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[prestaciones_session_dep] = _tenant_session_override

    fastapi_app.include_router(create_dashboard_router(), prefix="/api/v1")
    fastapi_app.dependency_overrides[dashboard_session_dep] = _tenant_session_override

    # Endpoint de consulta de auditoría
    from fastapi import Query as _Query
    @fastapi_app.get("/api/v1/auditoria")
    async def consultar_auditoria(
        tabla: str | None = None,
        usuario_id: str | None = None,
        limite: int = _Query(default=50, le=200),
    ):
        from sqlalchemy import select as _sel, text as _txt
        from .core.audit.infrastructure.orm_models import AuditLogModel
        async with session_factory() as s:
            ctx = TenantContext.current()
            if ctx and ctx.tenant_id:
                tid = str(ctx.tenant_id)
                await s.execute(_txt(f"SET LOCAL app.tenant_id = '{tid}'"))
            stmt = _sel(AuditLogModel).order_by(AuditLogModel.timestamp.desc()).limit(limite)
            if tabla:
                stmt = stmt.where(AuditLogModel.tabla_afectada == tabla)
            if usuario_id:
                from uuid import UUID as _UUID
                stmt = stmt.where(AuditLogModel.usuario_id == _UUID(usuario_id))
            rows = (await s.execute(stmt)).scalars().all()
            return [{
                "id": str(r.id), "tabla": r.tabla_afectada, "registro_id": str(r.registro_id),
                "accion": r.accion, "usuario_id": str(r.usuario_id),
                "timestamp": str(r.timestamp),
                "valores_antes": r.valores_antes, "valores_despues": r.valores_despues,
            } for r in rows]

    # Override session deps for Cycle 2 routers (registered via main.py _ROUTER_FACTORIES)
    _c2_session_deps = []
    try:
        from .modules.talento_humano.hoja_vida.api.router import _get_session as _hv_gs
        _c2_session_deps.append(_hv_gs)
    except ImportError:
        pass
    try:
        from .modules.talento_humano.expediente.api.router import _get_session as _exp_gs
        _c2_session_deps.append(_exp_gs)
    except ImportError:
        pass
    try:
        from .modules.talento_humano.situaciones.api.router import _get_session as _sit_gs
        _c2_session_deps.append(_sit_gs)
    except ImportError:
        pass
    try:
        from .modules.talento_humano.seleccion.api.router import _get_session as _sel_gs
        _c2_session_deps.append(_sel_gs)
    except ImportError:
        pass
    try:
        from .modules.talento_humano.dotacion.api.router import _get_session as _dot_gs
        _c2_session_deps.append(_dot_gs)
    except ImportError:
        pass
    try:
        from .modules.evaluacion.competencias.api.router import _get_session as _comp_gs
        _c2_session_deps.append(_comp_gs)
    except ImportError:
        pass
    try:
        from .modules.evaluacion.desempeno.api.router import _get_session as _eval_gs
        _c2_session_deps.append(_eval_gs)
    except ImportError:
        pass
    try:
        from .modules.evaluacion.manuales.api.router import _get_session as _man_gs
        _c2_session_deps.append(_man_gs)
    except ImportError:
        pass
    try:
        from .modules.estructura.calendario.api.router import _get_session as _cal_gs
        _c2_session_deps.append(_cal_gs)
    except ImportError:
        pass
    try:
        from .modules.estructura.sedes.api.router import _get_session as _sed_gs
        _c2_session_deps.append(_sed_gs)
    except ImportError:
        pass
    try:
        from .modules.estructura.entidad.api.router import _get_session as _ent_gs
        _c2_session_deps.append(_ent_gs)
    except ImportError:
        pass
    try:
        from .modules.estructura.organigrama.api.router import _get_session as _org_gs
        _c2_session_deps.append(_org_gs)
    except ImportError:
        pass
    try:
        from .modules.estructura.planta_cargos.api.router import _get_session as _pc_gs
        _c2_session_deps.append(_pc_gs)
    except ImportError:
        pass
    try:
        from .modules.integraciones.workflow.api.router import _get_session as _wf_gs
        _c2_session_deps.append(_wf_gs)
    except ImportError:
        pass
    try:
        from .modules.integraciones.notificaciones.api.router import _get_session as _notif_gs
        _c2_session_deps.append(_notif_gs)
    except ImportError:
        pass
    try:
        from .modules.integraciones.reportes.api.router import _get_session as _rep_gs
        _c2_session_deps.append(_rep_gs)
    except ImportError:
        pass

    for dep_fn in _c2_session_deps:
        fastapi_app.dependency_overrides[dep_fn] = _tenant_session_override

    fastapi_app.add_middleware(
        JWTAuthMiddleware,
        jwt_provider=jwt_provider,
        required=os.environ.get("AUTH_REQUIRED", "1") == "1",
    )

    # CORS para que el frontend en :3000 (Next.js dev) pueda llamar al API.
    cors_origins = os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:3001,http://localhost:3002",
    ).split(",")
    fastapi_app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in cors_origins],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    return fastapi_app


