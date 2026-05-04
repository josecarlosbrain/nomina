"""M33 --- Router /tramites."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.tramite_service import TramiteService
from ..domain.tramite import EstadoTramite, TramiteError, TipoTramite


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class TramiteIn(BaseModel):
    vinculacion_id: UUID
    tipo: TipoTramite
    entidad: str
    radicado: str
    fecha_radicacion: date
    valor_reclamado: Decimal
    fecha_vencimiento: date | None = None
    observaciones: str = ""
    incapacidad_id: UUID | None = None


class TramiteUpdateIn(BaseModel):
    estado: EstadoTramite
    valor_reconocido: Decimal | None = None
    observaciones: str | None = None


class TramiteOut(BaseModel):
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    tipo: str
    entidad: str
    radicado: str
    fecha_radicacion: date
    valor_reclamado: Decimal
    valor_reconocido: Decimal | None
    estado: str
    fecha_vencimiento: date | None
    observaciones: str
    incapacidad_id: UUID | None
    creado_at: str
    actualizado_at: str | None


class ResumenEntidadOut(BaseModel):
    resumen: dict[str, dict]


class ConciliacionItemOut(BaseModel):
    tramite_id: str
    vinculacion_id: str
    incapacidad_id: str | None
    tipo: str
    entidad: str
    radicado: str
    valor_reclamado: str
    valor_reconocido: str | None
    estado: str
    diferencia: str


# ---------------------------------------------------------------------------
# In-memory store (no ORM for this module)
# ---------------------------------------------------------------------------

_service = TramiteService()


# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------

async def _get_session() -> AsyncSession:  # pragma: no cover --- overridden
    raise NotImplementedError


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from ....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx is not None and ctx.tenant_id is not None:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "X-Tenant-Id requerido")
    try:
        return UUID(x_tenant_id)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id invalido")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_out(t) -> TramiteOut:
    return TramiteOut(
        id=t.id,
        tenant_id=t.tenant_id,
        vinculacion_id=t.vinculacion_id,
        tipo=t.tipo.value,
        entidad=t.entidad,
        radicado=t.radicado,
        fecha_radicacion=t.fecha_radicacion,
        valor_reclamado=t.valor_reclamado,
        valor_reconocido=t.valor_reconocido,
        estado=t.estado.value,
        fecha_vencimiento=t.fecha_vencimiento,
        observaciones=t.observaciones,
        incapacidad_id=t.incapacidad_id,
        creado_at=t.creado_at.isoformat(),
        actualizado_at=t.actualizado_at.isoformat() if t.actualizado_at else None,
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/tramites", tags=["tramites"])

    @router.post("/", response_model=TramiteOut, status_code=status.HTTP_201_CREATED)
    async def radicar(
        body: TramiteIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> TramiteOut:
        tramite = _service.radicar(
            tenant_id=tenant_id,
            vinculacion_id=body.vinculacion_id,
            tipo=body.tipo,
            entidad=body.entidad,
            radicado=body.radicado,
            fecha_radicacion=body.fecha_radicacion,
            valor_reclamado=body.valor_reclamado,
            fecha_vencimiento=body.fecha_vencimiento,
            observaciones=body.observaciones,
            incapacidad_id=body.incapacidad_id,
        )
        return _to_out(tramite)

    @router.get("/", response_model=list[TramiteOut])
    async def listar(
        vinculacion_id: UUID | None = Query(default=None),
        tipo: TipoTramite | None = Query(default=None),
        estado: EstadoTramite | None = Query(default=None),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> list[TramiteOut]:
        tramites = _service.listar(
            tenant_id=tenant_id,
            vinculacion_id=vinculacion_id,
            tipo=tipo,
            estado=estado,
        )
        return [_to_out(t) for t in tramites]

    @router.patch("/{tramite_id}", response_model=TramiteOut)
    async def actualizar(
        tramite_id: UUID,
        body: TramiteUpdateIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> TramiteOut:
        try:
            tramite = _service.actualizar_estado(
                tramite_id=tramite_id,
                estado=body.estado,
                valor_reconocido=body.valor_reconocido,
                observaciones=body.observaciones,
            )
        except TramiteError as exc:
            raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
        return _to_out(tramite)

    @router.get("/proximos-vencer", response_model=list[TramiteOut])
    async def proximos_vencer(
        dias: int = Query(default=30, ge=1),
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> list[TramiteOut]:
        tramites = _service.proximos_vencer(tenant_id=tenant_id, dias=dias)
        return [_to_out(t) for t in tramites]

    @router.get("/resumen", response_model=ResumenEntidadOut)
    async def resumen(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ResumenEntidadOut:
        data = _service.resumen_por_entidad(tenant_id=tenant_id)
        return ResumenEntidadOut(resumen=data)

    @router.get("/conciliacion-incapacidades", response_model=list[ConciliacionItemOut])
    async def conciliacion_incapacidades(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> list[ConciliacionItemOut]:
        items = _service.conciliacion_incapacidades(tenant_id=tenant_id)
        return [ConciliacionItemOut(**item) for item in items]

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
