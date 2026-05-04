"""M19 — Router /conciliacion."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.conciliacion_service import ConciliacionService
from ..domain.conciliacion import (
    ConciliacionError,
    SaldoLiquidado,
)


# ---------------------------------------------------------------------------
# Pydantic models
# ---------------------------------------------------------------------------

class SaldoIn(BaseModel):
    operador: str
    tipo: str
    valor_nomina: Decimal
    valor_pila: Decimal
    valor_extracto: Decimal


class IniciarIn(BaseModel):
    periodo_id: UUID
    fecha_cierre: date


class ConciliarIn(BaseModel):
    saldos: list[SaldoIn]


class PartidaOut(BaseModel):
    id: UUID
    concepto: str
    operador: str
    tipo: str
    valor: Decimal
    origen: str
    resuelta: bool


class ConciliacionOut(BaseModel):
    id: UUID
    periodo_id: UUID
    fecha_cierre: date
    estado: str
    partidas: list[PartidaOut]
    total_diferencias: Decimal


# ---------------------------------------------------------------------------
# In-memory store  (no ORM for this module)
# ---------------------------------------------------------------------------

_conciliaciones: dict[UUID, object] = {}


# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------

async def _get_session() -> AsyncSession:  # pragma: no cover — overridden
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
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "X-Tenant-Id inválido")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _to_out(conc, svc: ConciliacionService) -> ConciliacionOut:
    return ConciliacionOut(
        id=conc.id,
        periodo_id=conc.periodo_id,
        fecha_cierre=conc.fecha_cierre,
        estado=conc.estado.value,
        partidas=[
            PartidaOut(
                id=p.id,
                concepto=p.concepto,
                operador=p.operador,
                tipo=p.tipo.value,
                valor=p.valor,
                origen=p.origen,
                resuelta=p.resuelta,
            )
            for p in conc.partidas
        ],
        total_diferencias=svc.total_diferencias(conc),
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

def create_router() -> APIRouter:
    router = APIRouter(prefix="/conciliacion", tags=["conciliacion"])

    @router.post("/iniciar", response_model=ConciliacionOut, status_code=status.HTTP_201_CREATED)
    async def iniciar(
        body: IniciarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ConciliacionOut:
        svc = ConciliacionService()
        conc = svc.iniciar(tenant_id, body.periodo_id, body.fecha_cierre)
        _conciliaciones[conc.id] = conc
        return _to_out(conc, svc)

    @router.post("/{conciliacion_id}/conciliar", response_model=ConciliacionOut)
    async def conciliar(
        conciliacion_id: UUID,
        body: ConciliarIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ConciliacionOut:
        conc = _conciliaciones.get(conciliacion_id)
        if conc is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "conciliación no encontrada")
        from ..domain.conciliacion import TipoOperador
        saldos = [
            SaldoLiquidado(
                operador=s.operador,
                tipo=TipoOperador(s.tipo),
                valor_nomina=s.valor_nomina,
                valor_pila=s.valor_pila,
                valor_extracto=s.valor_extracto,
            )
            for s in body.saldos
        ]
        svc = ConciliacionService()
        try:
            svc.conciliar_saldos(conc, saldos)
        except ConciliacionError as exc:
            raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
        return _to_out(conc, svc)

    @router.post("/{conciliacion_id}/resolver/{partida_id}", response_model=ConciliacionOut)
    async def resolver_partida(
        conciliacion_id: UUID,
        partida_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ConciliacionOut:
        conc = _conciliaciones.get(conciliacion_id)
        if conc is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "conciliación no encontrada")
        svc = ConciliacionService()
        try:
            svc.resolver_partida(conc, partida_id)
        except ConciliacionError as exc:
            raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
        return _to_out(conc, svc)

    @router.get("/{conciliacion_id}", response_model=ConciliacionOut)
    async def obtener(
        conciliacion_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ) -> ConciliacionOut:
        conc = _conciliaciones.get(conciliacion_id)
        if conc is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "conciliación no encontrada")
        svc = ConciliacionService()
        return _to_out(conc, svc)

    return router


get_session_dependency = _get_session
get_tenant_dependency = _get_tenant_id
