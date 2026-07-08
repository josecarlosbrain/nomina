"""Calendario — FastAPI router."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import AmbitoFestivo, CalendarioFestivo, EventoInstitucional, TipoEvento, FESTIVOS_FIJOS, dias_habiles_entre
from ..infrastructure.repository import EventoRepository, FestivoRepository

class FestivoIn(BaseModel):
    fecha: date
    nombre: str = Field(..., max_length=200)
    ambito: AmbitoFestivo
    anio: int
    sede_id: Optional[UUID] = None

class FestivoOut(BaseModel):
    id: UUID
    fecha: date
    nombre: str
    ambito: AmbitoFestivo
    anio: int
    sede_id: Optional[UUID]

class EventoIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    fecha: date
    tipo: TipoEvento
    descripcion: Optional[str] = None
    aplica_como_no_laborable: bool = False

class EventoOut(BaseModel):
    id: UUID
    nombre: str
    fecha: date
    tipo: TipoEvento
    aplica_como_no_laborable: bool

async def _get_session() -> AsyncSession:  # pragma: no cover
    raise NotImplementedError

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

def create_router() -> APIRouter:
    r = APIRouter(tags=["calendario"])

    @r.get("/calendario/festivos", response_model=list[FestivoOut])
    async def listar_festivos(anio: int = Query(...), sede_id: Optional[UUID] = None, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = FestivoRepository(session)
        items = await repo.listar(x_tenant_id, anio, sede_id)
        return [FestivoOut(id=f.id, fecha=f.fecha, nombre=f.nombre, ambito=f.ambito, anio=f.anio, sede_id=f.sede_id) for f in items]

    @r.post("/calendario/festivos", response_model=FestivoOut, status_code=201)
    async def crear_festivo(body: FestivoIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = FestivoRepository(session)
        e = CalendarioFestivo(id=uuid4(), tenant_id=x_tenant_id, fecha=body.fecha, nombre=body.nombre, ambito=body.ambito, anio=body.anio, sede_id=body.sede_id)
        await repo.save(e)
        await session.commit()
        return FestivoOut(id=e.id, fecha=e.fecha, nombre=e.nombre, ambito=e.ambito, anio=e.anio, sede_id=e.sede_id)

    @r.post("/calendario/festivos/cargar-nacionales", status_code=201)
    async def cargar_nacionales(anio_desde: int = Query(...), anio_hasta: int = Query(...), x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = FestivoRepository(session)
        festivos = []
        for anio in range(anio_desde, anio_hasta + 1):
            for mes, dia, nombre in FESTIVOS_FIJOS:
                festivos.append(CalendarioFestivo(id=uuid4(), tenant_id=x_tenant_id, fecha=date(anio, mes, dia), nombre=nombre, ambito=AmbitoFestivo.NACIONAL, anio=anio))
        count = await repo.save_many(festivos)
        await session.commit()
        return {"count": count}

    @r.post("/calendario/eventos", response_model=EventoOut, status_code=201)
    async def crear_evento(body: EventoIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = EventoRepository(session)
        e = EventoInstitucional(id=uuid4(), tenant_id=x_tenant_id, nombre=body.nombre, fecha=body.fecha, tipo=body.tipo, descripcion=body.descripcion, aplica_como_no_laborable=body.aplica_como_no_laborable)
        await repo.save(e)
        await session.commit()
        return EventoOut(id=e.id, nombre=e.nombre, fecha=e.fecha, tipo=e.tipo, aplica_como_no_laborable=e.aplica_como_no_laborable)

    @r.get("/calendario/eventos", response_model=list[EventoOut])
    async def listar_eventos(anio: int = Query(...), x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = EventoRepository(session)
        items = await repo.listar(x_tenant_id, anio)
        return [EventoOut(id=e.id, nombre=e.nombre, fecha=e.fecha, tipo=e.tipo, aplica_como_no_laborable=e.aplica_como_no_laborable) for e in items]

    @r.get("/calendario/dias-habiles")
    async def calcular_dias_habiles(fecha_desde: date = Query(...), fecha_hasta: date = Query(...), sede_id: Optional[UUID] = None, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = FestivoRepository(session)
        anio = fecha_desde.year
        festivos = await repo.listar(x_tenant_id, anio, sede_id)
        dias = dias_habiles_entre(fecha_desde, fecha_hasta, festivos)
        return {"dias_habiles": dias, "fecha_desde": fecha_desde.isoformat(), "fecha_hasta": fecha_hasta.isoformat()}

    return r
