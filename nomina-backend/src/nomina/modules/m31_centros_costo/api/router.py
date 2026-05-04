"""M31 — Router /centros-costo."""
from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from ..infrastructure.orm import (
    AsignacionRepository,
    CentroCostoRepository,
)


class CentroCostoIn(BaseModel):
    codigo: str
    nombre: str


class CentroCostoOut(BaseModel):
    id: UUID
    codigo: str
    nombre: str
    estado: str


class CentroCostoUpdateIn(BaseModel):
    nombre: str | None = None
    estado: str | None = None


class AsignacionIn(BaseModel):
    centro_costo_id: UUID
    porcentaje: float


class AsignacionOut(BaseModel):
    id: UUID
    vinculacion_id: UUID
    centro_costo_id: UUID
    centro_costo_nombre: str | None = None
    centro_costo_codigo: str | None = None
    porcentaje: float


class SetAsignacionesIn(BaseModel):
    vinculacion_id: UUID
    asignaciones: list[AsignacionIn]


async def _get_session() -> AsyncSession:  # pragma: no cover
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


def create_router() -> APIRouter:
    router = APIRouter(prefix="/centros-costo", tags=["centros de costo"])

    # === CRUD Centros de Costo ===

    @router.get("", response_model=list[CentroCostoOut])
    async def listar(
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = CentroCostoRepository(session, tenant_id)
        rows = await repo.list_all()
        return [CentroCostoOut(id=r.id, codigo=r.codigo, nombre=r.nombre, estado=r.estado) for r in rows]

    @router.post("", response_model=CentroCostoOut, status_code=status.HTTP_201_CREATED)
    async def crear(
        body: CentroCostoIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = CentroCostoRepository(session, tenant_id)
        row = await repo.add(codigo=body.codigo, nombre=body.nombre)
        await session.commit()
        return CentroCostoOut(id=row.id, codigo=row.codigo, nombre=row.nombre, estado=row.estado)

    @router.patch("/{cc_id}", response_model=CentroCostoOut)
    async def actualizar(
        cc_id: UUID,
        body: CentroCostoUpdateIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        repo = CentroCostoRepository(session, tenant_id)
        updates = body.model_dump(exclude_none=True)
        row = await repo.update(cc_id, **updates)
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "centro de costo no encontrado")
        await session.commit()
        return CentroCostoOut(id=row.id, codigo=row.codigo, nombre=row.nombre, estado=row.estado)

    # === Asignaciones de empleados ===

    @router.get("/asignaciones/{vinculacion_id}", response_model=list[AsignacionOut])
    async def listar_asignaciones(
        vinculacion_id: UUID,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        asig_repo = AsignacionRepository(session, tenant_id)
        cc_repo = CentroCostoRepository(session, tenant_id)
        rows = await asig_repo.list_by_vinculacion(vinculacion_id)
        result = []
        for r in rows:
            cc = await cc_repo.get(r.centro_costo_id)
            result.append(AsignacionOut(
                id=r.id,
                vinculacion_id=r.vinculacion_id,
                centro_costo_id=r.centro_costo_id,
                centro_costo_nombre=cc.nombre if cc else None,
                centro_costo_codigo=cc.codigo if cc else None,
                porcentaje=float(r.porcentaje),
            ))
        return result

    @router.put("/asignaciones", response_model=list[AsignacionOut])
    async def set_asignaciones(
        body: SetAsignacionesIn,
        session: AsyncSession = Depends(_get_session),
        tenant_id: UUID = Depends(_get_tenant_id),
    ):
        asig_repo = AsignacionRepository(session, tenant_id)
        cc_repo = CentroCostoRepository(session, tenant_id)
        try:
            rows = await asig_repo.set_asignaciones(
                body.vinculacion_id,
                [{"centro_costo_id": a.centro_costo_id, "porcentaje": a.porcentaje} for a in body.asignaciones],
            )
        except ValueError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
        await session.commit()
        result = []
        for r in rows:
            cc = await cc_repo.get(r.centro_costo_id)
            result.append(AsignacionOut(
                id=r.id,
                vinculacion_id=r.vinculacion_id,
                centro_costo_id=r.centro_costo_id,
                centro_costo_nombre=cc.nombre if cc else None,
                centro_costo_codigo=cc.codigo if cc else None,
                porcentaje=float(r.porcentaje),
            ))
        return result

    return router


get_session_dependency = _get_session
