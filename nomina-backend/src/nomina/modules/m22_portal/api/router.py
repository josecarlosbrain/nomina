"""M22 — Router /portal."""
from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.portal_service import PortalService
from ..domain.exceptions import (
    AccesoExpiradoError,
    AccesoNoAutorizadoError,
    TenantMismatchError,
)
from ..domain.sesion_empleado import EstadoVinculacionPortal, SesionEmpleado
from ..infrastructure.portal_repository import PortalRepository


class SesionUpsertIn(BaseModel):
    vinculacion_id: UUID
    estado: EstadoVinculacionPortal
    fecha_retiro: date | None = None


class DesprendibleQuery(BaseModel):
    vinculacion_id: UUID
    periodo_id: UUID


async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    # Prefer TenantContext (set by JWTAuthMiddleware); fallback al header.
    from ....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx is not None and ctx.tenant_id is not None:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    try:
        return UUID(x_tenant_id)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id inválido")


def _map_error(exc: Exception) -> HTTPException:
    if isinstance(exc, AccesoExpiradoError):
        return HTTPException(status.HTTP_410_GONE, str(exc))
    if isinstance(exc, (AccesoNoAutorizadoError, TenantMismatchError)):
        return HTTPException(status.HTTP_403_FORBIDDEN, str(exc))
    return HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))


def create_router() -> APIRouter:
    router = APIRouter(prefix="/portal", tags=["portal"])

    @router.put("/sesion", status_code=status.HTTP_204_NO_CONTENT)
    async def upsert_sesion(
        body: SesionUpsertIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = PortalRepository(session, tenant_id)
        await repo.upsert_sesion(
            SesionEmpleado(
                tenant_id=tenant_id,
                vinculacion_id=body.vinculacion_id,
                estado=body.estado,
                fecha_retiro=body.fecha_retiro,
            )
        )
        await session.commit()
        return None

    @router.post("/desprendible")
    async def consultar_desprendible(
        body: DesprendibleQuery,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> dict:
        repo = PortalRepository(session, tenant_id)
        sesion = await repo.get_sesion(body.vinculacion_id)
        if sesion is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "sesión no registrada")
        svc = PortalService()
        try:
            res = svc.consultar_desprendible(
                sesion=sesion,
                vinculacion_id=body.vinculacion_id,
                periodo_id=body.periodo_id,
                tenant_recurso=tenant_id,
            )
        except Exception as exc:
            raise _map_error(exc)
        # Si fue post-retiro, persistimos auditoría LEGAL-07
        if sesion.estado != EstadoVinculacionPortal.ACTIVA:
            await repo.append_audit(
                vinculacion_id=body.vinculacion_id,
                motivo="POST_RETIREMENT_ACCESS",
                recurso="desprendible",
                detalle={"periodo_id": str(body.periodo_id)},
            )
            await session.commit()
        return res

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
