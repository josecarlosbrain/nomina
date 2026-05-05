"""Sedes — FastAPI router."""
from __future__ import annotations
from typing import Optional
from uuid import UUID, uuid4
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import Sede, TipoSede
from ..infrastructure.repository import SedeRepository

class SedeIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    tipo: TipoSede
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    departamento: Optional[str] = None
    telefono: Optional[str] = None
    centro_costo_id: Optional[UUID] = None

class SedeOut(BaseModel):
    id: UUID
    nombre: str
    tipo: TipoSede
    direccion: Optional[str]
    ciudad: Optional[str]
    departamento: Optional[str]
    telefono: Optional[str]
    centro_costo_id: Optional[UUID]
    activa: bool

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError
def get_session_dependency():
    return _get_session

def create_router() -> APIRouter:
    r = APIRouter(tags=["sedes"])

    @r.post("/sedes", response_model=SedeOut, status_code=201)
    async def crear(body: SedeIn, x_tenant_id: UUID = Header(...), session: AsyncSession = Depends(_get_session)):
        repo = SedeRepository(session)
        e = Sede(id=uuid4(), tenant_id=x_tenant_id, **body.model_dump())
        await repo.save(e)
        await session.commit()
        return _out(e)

    @r.get("/sedes", response_model=list[SedeOut])
    async def listar(activas: bool = True, x_tenant_id: UUID = Header(...), session: AsyncSession = Depends(_get_session)):
        repo = SedeRepository(session)
        items = await repo.listar(x_tenant_id, activas)
        return [_out(s) for s in items]

    @r.put("/sedes/{sede_id}", response_model=SedeOut)
    async def actualizar(sede_id: UUID, body: SedeIn, x_tenant_id: UUID = Header(...), session: AsyncSession = Depends(_get_session)):
        repo = SedeRepository(session)
        existing = await repo.get(sede_id)
        if not existing:
            raise HTTPException(404, "Sede no encontrada")
        for k, v in body.model_dump().items():
            setattr(existing, k, v)
        await repo.update(existing)
        await session.commit()
        return _out(existing)

    @r.patch("/sedes/{sede_id}/desactivar", status_code=204)
    async def desactivar(sede_id: UUID, x_tenant_id: UUID = Header(...), session: AsyncSession = Depends(_get_session)):
        repo = SedeRepository(session)
        existing = await repo.get(sede_id)
        if not existing:
            raise HTTPException(404, "Sede no encontrada")
        existing.activa = False
        await repo.update(existing)
        await session.commit()

    return r

def _out(e):
    return SedeOut(id=e.id, nombre=e.nombre, tipo=e.tipo, direccion=e.direccion, ciudad=e.ciudad, departamento=e.departamento, telefono=e.telefono, centro_costo_id=e.centro_costo_id, activa=e.activa)
