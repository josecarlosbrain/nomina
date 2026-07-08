"""Planta de Cargos — FastAPI router."""
from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, Header, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import GradoSalarial, NaturalezaEmpleo
from ..infrastructure.repository import ClasificacionRepository, GradoSalarialRepository, NomenclaturaDafpRepository

class GradoIn(BaseModel):
    nivel: str = Field(..., max_length=30)
    grado: str = Field(..., max_length=10)
    denominacion: str = Field(..., max_length=200)
    asignacion_basica: Decimal
    vigencia_desde: date

class GradoOut(BaseModel):
    id: UUID
    nivel: str
    grado: str
    denominacion: str
    asignacion_basica: Decimal
    vigencia_desde: date

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError

async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    from .....core.tenant.domain.tenant_context import TenantContext
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        from fastapi import HTTPException
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)
def get_session_dependency():
    return _get_session

def create_router() -> APIRouter:
    r = APIRouter(tags=["planta-cargos"])

    @r.post("/planta-cargos/grados", response_model=GradoOut, status_code=201)
    async def crear_grado(body: GradoIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = GradoSalarialRepository(session)
        e = GradoSalarial(id=uuid4(), tenant_id=x_tenant_id, **body.model_dump())
        await repo.save(e)
        await session.commit()
        return GradoOut(id=e.id, nivel=e.nivel, grado=e.grado, denominacion=e.denominacion, asignacion_basica=e.asignacion_basica, vigencia_desde=e.vigencia_desde)

    @r.get("/planta-cargos/grados", response_model=list[GradoOut])
    async def listar_grados(vigencia: Optional[date] = None,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = GradoSalarialRepository(session)
        items = await repo.listar(x_tenant_id, vigencia)
        return [GradoOut(id=g.id, nivel=g.nivel, grado=g.grado, denominacion=g.denominacion, asignacion_basica=g.asignacion_basica, vigencia_desde=g.vigencia_desde) for g in items]

    @r.get("/planta-cargos/clasificaciones")
    async def listar_clasificaciones( x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = ClasificacionRepository(session)
        items = await repo.listar(x_tenant_id)
        return [{"id": c.id, "codigo": c.codigo, "nombre": c.nombre, "naturaleza": c.naturaleza.value} for c in items]

    @r.get("/planta-cargos/nomenclatura-dafp")
    async def listar_dafp( x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = NomenclaturaDafpRepository(session)
        items = await repo.listar(x_tenant_id)
        return [{"id": n.id, "codigo": n.codigo, "denominacion": n.denominacion, "nivel": n.nivel} for n in items]

    return r
