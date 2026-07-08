"""Organigrama — FastAPI router."""
from __future__ import annotations
from typing import Optional
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import Dependencia, NivelDependencia, construir_arbol
from ..infrastructure.repository import DependenciaRepository

class DepIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    codigo: str = Field(..., max_length=20)
    nivel: NivelDependencia
    parent_id: Optional[UUID] = None
    sigla: Optional[str] = None
    tipo: Optional[str] = None
    centro_costo_id: Optional[UUID] = None
    sede_id: Optional[UUID] = None
    responsable_vinc_id: Optional[UUID] = None
    orden: int = 0

class DepOut(BaseModel):
    id: UUID
    nombre: str
    codigo: str
    nivel: NivelDependencia
    parent_id: Optional[UUID]
    sigla: Optional[str]
    responsable_vinc_id: Optional[UUID]
    centro_costo_id: Optional[UUID]
    sede_id: Optional[UUID]
    orden: int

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
    r = APIRouter(tags=["organigrama"])

    @r.post("/organigrama/dependencias", response_model=DepOut, status_code=201)
    async def crear(body: DepIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = DependenciaRepository(session)
        e = Dependencia(id=uuid4(), tenant_id=x_tenant_id, **body.model_dump())
        await repo.save(e)
        await session.commit()
        return _out(e)

    @r.get("/organigrama/dependencias", response_model=list[DepOut])
    async def listar( x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = DependenciaRepository(session)
        items = await repo.listar(x_tenant_id)
        return [_out(d) for d in items]

    @r.get("/organigrama/arbol")
    async def arbol( x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = DependenciaRepository(session)
        deps = await repo.listar(x_tenant_id)
        tree = construir_arbol(deps)
        return [_tree_out(n) for n in tree]

    @r.put("/organigrama/dependencias/{dep_id}", response_model=DepOut)
    async def actualizar(dep_id: UUID, body: DepIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = DependenciaRepository(session)
        existing = await repo.get(dep_id)
        if not existing:
            raise HTTPException(404, "Dependencia no encontrada")
        for k, v in body.model_dump().items():
            setattr(existing, k, v)
        await repo.update(existing)
        await session.commit()
        return _out(existing)

    @r.delete("/organigrama/dependencias/{dep_id}", status_code=204)
    async def eliminar(dep_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = DependenciaRepository(session)
        await repo.delete(dep_id)
        await session.commit()

    @r.get("/organigrama/sin-responsable", response_model=list[DepOut])
    async def sin_responsable( x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = DependenciaRepository(session)
        items = await repo.sin_responsable(x_tenant_id)
        return [_out(d) for d in items]

    return r

def _out(d):
    return DepOut(id=d.id, nombre=d.nombre, codigo=d.codigo, nivel=d.nivel, parent_id=d.parent_id, sigla=d.sigla, responsable_vinc_id=d.responsable_vinc_id, centro_costo_id=d.centro_costo_id, sede_id=d.sede_id, orden=d.orden)

def _tree_out(n):
    return {"dependencia": _out(n.dependencia).model_dump(), "hijos": [_tree_out(h) for h in n.hijos]}
