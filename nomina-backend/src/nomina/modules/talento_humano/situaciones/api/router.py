"""Situaciones Administrativas — FastAPI router."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.situacion_service import SituacionAdminService
from ..domain.entities import (
    DuracionExcedidaError,
    EstadoSituacion,
    ImpactoNomina,
    SolapamientoError,
    TipoSituacion,
    TransicionInvalidaError,
)
from ..infrastructure.repository import SituacionRepository


# ── Schemas ────────────────────────────────────────────────────────────

class SituacionIn(BaseModel):
    tipo: TipoSituacion
    fecha_inicio: date
    fecha_fin: Optional[date] = None
    acto_administrativo: Optional[str] = Field(None, max_length=200)
    motivo: Optional[str] = None
    decreto_ref: Optional[str] = Field(None, max_length=100)


class SituacionOut(BaseModel):
    id: UUID
    vinculacion_id: UUID
    tipo: TipoSituacion
    fecha_inicio: date
    fecha_fin: Optional[date]
    acto_administrativo: Optional[str]
    motivo: Optional[str]
    decreto_ref: Optional[str]
    estado: EstadoSituacion
    dias: int
    impacto_nomina: ImpactoNomina


class CambioEstadoIn(BaseModel):
    estado: EstadoSituacion
    motivo: Optional[str] = None


class AlertaOut(BaseModel):
    situacion_id: UUID
    vinculacion_id: UUID
    tipo: TipoSituacion
    fecha_fin: date
    dias_restantes: int


class ImpactoOut(BaseModel):
    tipo_impacto: ImpactoNomina
    dias_afectados: int
    situacion_id: UUID
    tipo_situacion: TipoSituacion


# ── Router ─────────────────────────────────────────────────────────────

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError("session dependency must be overridden")


async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from .....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)


def get_session_dependency():
    return _get_session


def _get_service(session: AsyncSession, tenant_id: UUID) -> SituacionAdminService:
    return SituacionAdminService(SituacionRepository(session), tenant_id)


def create_router() -> APIRouter:
    router = APIRouter(tags=["situaciones-administrativas"])

    # Static routes MUST come before /{vinculacion_id} to avoid path conflict
    @router.get("/situaciones-administrativas/activas", response_model=list[SituacionOut])
    async def listar_activas(
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        items = await svc.listar_activas()
        return [_out(i) for i in items]

    @router.get("/situaciones-administrativas/alertas", response_model=list[AlertaOut])
    async def alertas_vencimiento(
        dias: int = Query(15, ge=1, le=90),
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        alertas = await svc.obtener_alertas_vencimiento(dias)
        return [AlertaOut(
            situacion_id=a.situacion_id, vinculacion_id=a.vinculacion_id,
            tipo=a.tipo, fecha_fin=a.fecha_fin, dias_restantes=a.dias_restantes,
        ) for a in alertas]

    @router.post(
        "/situaciones-administrativas/{vinculacion_id}",
        response_model=SituacionOut,
        status_code=201,
    )
    async def crear_situacion(
        vinculacion_id: UUID,
        body: SituacionIn,
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        try:
            result = await svc.crear(
                vinculacion_id=vinculacion_id,
                tipo=body.tipo,
                fecha_inicio=body.fecha_inicio,
                fecha_fin=body.fecha_fin,
                acto_administrativo=body.acto_administrativo,
                motivo=body.motivo,
                decreto_ref=body.decreto_ref,
            )
        except SolapamientoError as e:
            raise HTTPException(status_code=409, detail=str(e))
        except DuracionExcedidaError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        await session.commit()
        return _out(result)

    @router.get(
        "/situaciones-administrativas/{vinculacion_id}",
        response_model=list[SituacionOut],
    )
    async def listar_por_empleado(
        vinculacion_id: UUID,
        tipo: Optional[TipoSituacion] = Query(None),
        estado: Optional[EstadoSituacion] = Query(None),
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        items = await svc.listar_por_empleado(vinculacion_id, tipo, estado)
        return [_out(i) for i in items]

    @router.patch(
        "/situaciones-administrativas/cambiar-estado/{situacion_id}",
        response_model=SituacionOut,
    )
    async def cambiar_estado(
        situacion_id: UUID,
        body: CambioEstadoIn,
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        try:
            result = await svc.cambiar_estado(situacion_id, body.estado, body.motivo)
        except TransicionInvalidaError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))
        await session.commit()
        return _out(result)

    @router.get(
        "/situaciones-administrativas/impacto/{situacion_id}",
        response_model=ImpactoOut,
    )
    async def impacto_nomina(
        situacion_id: UUID,
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        try:
            result = await svc.calcular_impacto_nomina(situacion_id)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))
        return ImpactoOut(
            tipo_impacto=result.tipo_impacto, dias_afectados=result.dias_afectados,
            situacion_id=result.situacion_id, tipo_situacion=result.tipo_situacion,
        )

    @router.get(
        "/situaciones-administrativas/unificada/{vinculacion_id}",
        response_model=list[SituacionOut],
    )
    async def vista_unificada(
        vinculacion_id: UUID,
        x_tenant_id: UUID = Depends(_get_tenant_id),
        session: AsyncSession = Depends(_get_session),
    ):
        svc = _get_service(session, x_tenant_id)
        items = await svc.obtener_vista_unificada(vinculacion_id)
        return [_out(i) for i in items]

    return router


def _out(e) -> SituacionOut:
    return SituacionOut(
        id=e.id, vinculacion_id=e.vinculacion_id, tipo=e.tipo,
        fecha_inicio=e.fecha_inicio, fecha_fin=e.fecha_fin,
        acto_administrativo=e.acto_administrativo, motivo=e.motivo,
        decreto_ref=e.decreto_ref, estado=e.estado,
        dias=e.dias, impacto_nomina=e.impacto_nomina,
    )
