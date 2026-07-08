"""Competencias — FastAPI router."""
from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import Competencia, TipoCompetencia
from ..infrastructure.repository import CompetenciaRepository
from .....core.tenant.domain.tenant_context import TenantContext


class CompetenciaIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    descripcion: Optional[str] = None
    tipo: TipoCompetencia
    nivel_jerarquico: Optional[str] = None

class CompetenciaOut(BaseModel):
    id: UUID
    nombre: str
    descripcion: Optional[str]
    tipo: TipoCompetencia
    nivel_jerarquico: Optional[str]
    activo: bool


async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError

async def _get_tenant_id(x_tenant_id: str | None = Header(default=None)) -> UUID:
    ctx = TenantContext.current()
    if ctx and ctx.tenant_id:
        return ctx.tenant_id
    if x_tenant_id is None:
        raise HTTPException(422, "X-Tenant-Id requerido")
    return UUID(x_tenant_id)

def get_session_dependency():
    return _get_session

def create_router() -> APIRouter:
    r = APIRouter(tags=["competencias"])

    @r.post("/competencias", response_model=CompetenciaOut, status_code=201)
    async def crear(body: CompetenciaIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = CompetenciaRepository(session)
        e = Competencia(id=uuid4(), tenant_id=x_tenant_id, nombre=body.nombre, descripcion=body.descripcion, tipo=body.tipo, nivel_jerarquico=body.nivel_jerarquico)
        await repo.save(e)
        await session.commit()
        return _out(e)

    @r.get("/competencias", response_model=list[CompetenciaOut])
    async def listar(tipo: Optional[TipoCompetencia] = None, nivel: Optional[str] = None, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = CompetenciaRepository(session)
        items = await repo.listar(x_tenant_id, tipo, nivel)
        return [_out(c) for c in items]

    @r.put("/competencias/{comp_id}", response_model=CompetenciaOut)
    async def actualizar(comp_id: UUID, body: CompetenciaIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = CompetenciaRepository(session)
        existing = await repo.get(comp_id)
        if not existing:
            raise HTTPException(404, "Competencia no encontrada")
        existing.nombre = body.nombre
        existing.descripcion = body.descripcion
        existing.tipo = body.tipo
        existing.nivel_jerarquico = body.nivel_jerarquico
        await repo.update(existing)
        await session.commit()
        return _out(existing)

    @r.delete("/competencias/{comp_id}", status_code=204)
    async def eliminar(comp_id: UUID, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = CompetenciaRepository(session)
        await repo.delete(comp_id)
        await session.commit()

    return r

def _out(e):
    return CompetenciaOut(id=e.id, nombre=e.nombre, descripcion=e.descripcion, tipo=e.tipo, nivel_jerarquico=e.nivel_jerarquico, activo=e.activo)
