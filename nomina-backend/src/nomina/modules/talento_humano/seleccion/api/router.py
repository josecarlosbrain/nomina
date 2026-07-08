"""Selección — FastAPI router."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.seleccion_service import SeleccionService
from ..domain.entities import EstadoConvocatoria, TransicionConvocatoriaError
from ..infrastructure.repository import (
    ConvocatoriaRepository, CriterioRepository,
    EvaluacionRepository, PostulanteRepository,
)


class ConvocatoriaIn(BaseModel):
    cargo_id: UUID
    dependencia_id: Optional[UUID] = None
    requisitos_texto: Optional[str] = None
    fecha_apertura: date
    fecha_cierre: date

class ConvocatoriaOut(BaseModel):
    id: UUID
    cargo_id: UUID
    dependencia_id: Optional[UUID]
    fecha_apertura: date
    fecha_cierre: date
    estado: EstadoConvocatoria

class PostulanteIn(BaseModel):
    cedula: str = Field(..., max_length=20)
    nombres: str = Field(..., max_length=120)
    apellidos: str = Field(..., max_length=120)
    email: Optional[str] = None
    telefono: Optional[str] = None
    es_interno: bool = False

class PostulanteOut(BaseModel):
    id: UUID
    cedula: str
    nombres: str
    apellidos: str
    email: Optional[str]
    telefono: Optional[str]
    es_interno: bool
    seleccionado: bool

class CriterioIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    peso_porcentual: Decimal
    puntaje_maximo: Decimal

class EvalIn(BaseModel):
    criterio_id: UUID
    puntaje: Decimal
    observaciones: Optional[str] = None

class RankingOut(BaseModel):
    postulante_id: UUID
    nombres: str
    apellidos: str
    puntaje_total: Decimal
    posicion: int

class CambioEstadoIn(BaseModel):
    estado: EstadoConvocatoria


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

def _svc(session: AsyncSession, tid: UUID) -> SeleccionService:
    return SeleccionService(
        ConvocatoriaRepository(session), PostulanteRepository(session),
        CriterioRepository(session), EvaluacionRepository(session), tid,
    )

def create_router() -> APIRouter:
    r = APIRouter(tags=["seleccion"])

    @r.post("/seleccion/convocatorias", response_model=ConvocatoriaOut, status_code=201)
    async def crear(body: ConvocatoriaIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            c = await svc.crear_convocatoria(body.model_dump())
        except ValueError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return ConvocatoriaOut(id=c.id, cargo_id=c.cargo_id, dependencia_id=c.dependencia_id, fecha_apertura=c.fecha_apertura, fecha_cierre=c.fecha_cierre, estado=c.estado)

    @r.get("/seleccion/convocatorias", response_model=list[ConvocatoriaOut])
    async def listar(estado: Optional[EstadoConvocatoria] = None,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc._conv.listar(estado)
        return [ConvocatoriaOut(id=c.id, cargo_id=c.cargo_id, dependencia_id=c.dependencia_id, fecha_apertura=c.fecha_apertura, fecha_cierre=c.fecha_cierre, estado=c.estado) for c in items]

    @r.patch("/seleccion/convocatorias/{conv_id}/estado", response_model=ConvocatoriaOut)
    async def cambiar_estado(conv_id: UUID, body: CambioEstadoIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            c = await svc.cambiar_estado(conv_id, body.estado)
        except (ValueError, TransicionConvocatoriaError) as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return ConvocatoriaOut(id=c.id, cargo_id=c.cargo_id, dependencia_id=c.dependencia_id, fecha_apertura=c.fecha_apertura, fecha_cierre=c.fecha_cierre, estado=c.estado)

    @r.post("/seleccion/convocatorias/{conv_id}/postulantes", response_model=PostulanteOut, status_code=201)
    async def registrar_postulante(conv_id: UUID, body: PostulanteIn,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            p = await svc.registrar_postulante(conv_id, body.model_dump())
        except ValueError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return PostulanteOut(id=p.id, cedula=p.cedula, nombres=p.nombres, apellidos=p.apellidos, email=p.email, telefono=p.telefono, es_interno=p.es_interno, seleccionado=p.seleccionado)

    @r.get("/seleccion/convocatorias/{conv_id}/postulantes", response_model=list[PostulanteOut])
    async def listar_postulantes(conv_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.listar_postulantes(conv_id)
        return [PostulanteOut(id=p.id, cedula=p.cedula, nombres=p.nombres, apellidos=p.apellidos, email=p.email, telefono=p.telefono, es_interno=p.es_interno, seleccionado=p.seleccionado) for p in items]

    @r.post("/seleccion/convocatorias/{conv_id}/criterios", response_model=list[dict], status_code=201)
    async def configurar_criterios(conv_id: UUID, criterios: list[CriterioIn],  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            items = await svc.configurar_criterios(conv_id, [c.model_dump() for c in criterios])
        except ValueError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return [{"id": c.id, "nombre": c.nombre, "peso_porcentual": c.peso_porcentual} for c in items]

    @r.post("/seleccion/postulantes/{postulante_id}/evaluar", status_code=201)
    async def evaluar(postulante_id: UUID, evaluaciones: list[EvalIn],  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        await svc.evaluar_postulante(postulante_id, [e.model_dump() for e in evaluaciones])
        await session.commit()
        return {"status": "ok"}

    @r.get("/seleccion/convocatorias/{conv_id}/ranking", response_model=list[RankingOut])
    async def ranking(conv_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        items = await svc.obtener_ranking(conv_id)
        return [RankingOut(postulante_id=r.postulante_id, nombres=r.nombres, apellidos=r.apellidos, puntaje_total=r.puntaje_total, posicion=r.posicion) for r in items]

    @r.post("/seleccion/convocatorias/{conv_id}/seleccionar/{postulante_id}", response_model=PostulanteOut)
    async def seleccionar(conv_id: UUID, postulante_id: UUID,  x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            p = await svc.seleccionar_postulante(conv_id, postulante_id)
        except ValueError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return PostulanteOut(id=p.id, cedula=p.cedula, nombres=p.nombres, apellidos=p.apellidos, email=p.email, telefono=p.telefono, es_interno=p.es_interno, seleccionado=p.seleccionado)

    return r
