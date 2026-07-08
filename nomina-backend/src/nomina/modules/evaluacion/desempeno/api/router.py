"""Evaluación de Desempeño — FastAPI router."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.evaluacion_service import EvaluacionService
from ..domain.entities import EstadoPeriodoEval, PesosInvalidosError, TransicionPeriodoError
from ..infrastructure.repository import (
    CalificacionRepository, CompromisoRepository, CompetenciaEvalRepository,
    EvidenciaRepository, PeriodoEvalRepository,
)


class EscalaIn(BaseModel):
    nombre: str = Field(..., max_length=100)
    rango_min: Decimal
    rango_max: Decimal

class PeriodoIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    fecha_inicio: date
    fecha_fin: date
    peso_compromisos: Decimal = Decimal("70")
    peso_competencias: Decimal = Decimal("30")
    escalas: list[EscalaIn] = []

class PeriodoOut(BaseModel):
    id: UUID
    nombre: str
    fecha_inicio: date
    fecha_fin: date
    estado: EstadoPeriodoEval
    peso_compromisos: Decimal
    peso_competencias: Decimal

class CompromisoIn(BaseModel):
    descripcion: str
    peso_porcentual: Decimal
    meta: str
    indicador: Optional[str] = None

class CompromisoOut(BaseModel):
    id: UUID
    descripcion: str
    peso_porcentual: Decimal
    meta: str
    avance_porcentual: Optional[Decimal]
    resultado_puntaje: Optional[Decimal]

class SeguimientoIn(BaseModel):
    avance: Decimal
    observaciones: str

class EvidenciaIn(BaseModel):
    descripcion: str

class CompEvalIn(BaseModel):
    competencia_id: UUID
    puntaje: Decimal
    observaciones: Optional[str] = None

class CalificacionOut(BaseModel):
    id: UUID
    periodo_id: UUID
    vinculacion_id: UUID
    puntaje_compromisos: Decimal
    puntaje_competencias: Decimal
    puntaje_total: Decimal
    nivel: str
    observaciones: Optional[str]

class CalificarIn(BaseModel):
    observaciones: str
    evaluador_id: Optional[UUID] = None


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

def _svc(s: AsyncSession, tid: UUID) -> EvaluacionService:
    return EvaluacionService(
        PeriodoEvalRepository(s), CompromisoRepository(s), EvidenciaRepository(s),
        CompetenciaEvalRepository(s), CalificacionRepository(s), tid,
    )

def create_router() -> APIRouter:
    r = APIRouter(tags=["evaluacion"])

    @r.post("/evaluacion/periodos", response_model=PeriodoOut, status_code=201)
    async def crear_periodo(body: PeriodoIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            data = {"nombre": body.nombre, "fecha_inicio": body.fecha_inicio, "fecha_fin": body.fecha_fin, "peso_compromisos": body.peso_compromisos, "peso_competencias": body.peso_competencias}
            escalas = [e.model_dump() for e in body.escalas] if body.escalas else None
            p = await svc.crear_periodo(data, escalas)
        except (ValueError, PesosInvalidosError) as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return PeriodoOut(id=p.id, nombre=p.nombre, fecha_inicio=p.fecha_inicio, fecha_fin=p.fecha_fin, estado=p.estado, peso_compromisos=p.peso_compromisos, peso_competencias=p.peso_competencias)

    @r.get("/evaluacion/periodos", response_model=list[PeriodoOut])
    async def listar_periodos(x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        repo = PeriodoEvalRepository(session)
        items = await repo.listar(x_tenant_id)
        return [PeriodoOut(id=p.id, nombre=p.nombre, fecha_inicio=p.fecha_inicio, fecha_fin=p.fecha_fin, estado=p.estado, peso_compromisos=p.peso_compromisos, peso_competencias=p.peso_competencias) for p in items]

    @r.patch("/evaluacion/periodos/{periodo_id}/estado", response_model=PeriodoOut)
    async def cambiar_estado(periodo_id: UUID, estado: EstadoPeriodoEval = Query(...), x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            p = await svc.cambiar_estado_periodo(periodo_id, estado)
        except (TransicionPeriodoError, ValueError) as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return PeriodoOut(id=p.id, nombre=p.nombre, fecha_inicio=p.fecha_inicio, fecha_fin=p.fecha_fin, estado=p.estado, peso_compromisos=p.peso_compromisos, peso_competencias=p.peso_competencias)

    @r.post("/evaluacion/periodos/{periodo_id}/compromisos/{vinculacion_id}", response_model=list[CompromisoOut], status_code=201)
    async def concertar(periodo_id: UUID, vinculacion_id: UUID, compromisos: list[CompromisoIn], x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            items = await svc.concertar_compromisos(periodo_id, vinculacion_id, [c.model_dump() for c in compromisos])
        except PesosInvalidosError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return [CompromisoOut(id=c.id, descripcion=c.descripcion, peso_porcentual=c.peso_porcentual, meta=c.meta, avance_porcentual=c.avance_porcentual, resultado_puntaje=c.resultado_puntaje) for c in items]

    @r.patch("/evaluacion/compromisos/{compromiso_id}/seguimiento", response_model=CompromisoOut)
    async def seguimiento(compromiso_id: UUID, body: SeguimientoIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            c = await svc.registrar_seguimiento(compromiso_id, body.avance, body.observaciones)
        except ValueError as e:
            raise HTTPException(404, str(e))
        await session.commit()
        return CompromisoOut(id=c.id, descripcion=c.descripcion, peso_porcentual=c.peso_porcentual, meta=c.meta, avance_porcentual=c.avance_porcentual, resultado_puntaje=c.resultado_puntaje)

    @r.post("/evaluacion/compromisos/{compromiso_id}/evidencias", status_code=201)
    async def agregar_evidencia(compromiso_id: UUID, body: EvidenciaIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        ev = await svc.registrar_evidencia(compromiso_id, body.descripcion)
        await session.commit()
        return {"id": ev.id, "descripcion": ev.descripcion}

    @r.post("/evaluacion/periodos/{periodo_id}/competencias/{vinculacion_id}", status_code=201)
    async def evaluar_competencias(periodo_id: UUID, vinculacion_id: UUID, evaluaciones: list[CompEvalIn], x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        await svc.evaluar_competencias(periodo_id, vinculacion_id, [e.model_dump() for e in evaluaciones])
        await session.commit()
        return {"status": "ok"}

    @r.post("/evaluacion/periodos/{periodo_id}/calificar/{vinculacion_id}", response_model=CalificacionOut)
    async def calificar(periodo_id: UUID, vinculacion_id: UUID, body: CalificarIn, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        try:
            cal = await svc.calificar(periodo_id, vinculacion_id, body.observaciones, body.evaluador_id)
        except ValueError as e:
            raise HTTPException(400, str(e))
        await session.commit()
        return CalificacionOut(id=cal.id, periodo_id=cal.periodo_id, vinculacion_id=cal.vinculacion_id, puntaje_compromisos=cal.puntaje_compromisos, puntaje_competencias=cal.puntaje_competencias, puntaje_total=cal.puntaje_total, nivel=cal.nivel, observaciones=cal.observaciones)

    @r.get("/evaluacion/periodos/{periodo_id}/calificacion/{vinculacion_id}", response_model=CalificacionOut | None)
    async def obtener_calificacion(periodo_id: UUID, vinculacion_id: UUID, x_tenant_id: UUID = Depends(_get_tenant_id), session: AsyncSession = Depends(_get_session)):
        svc = _svc(session, x_tenant_id)
        cal = await svc.obtener_calificacion(periodo_id, vinculacion_id)
        if not cal:
            return None
        return CalificacionOut(id=cal.id, periodo_id=cal.periodo_id, vinculacion_id=cal.vinculacion_id, puntaje_compromisos=cal.puntaje_compromisos, puntaje_competencias=cal.puntaje_competencias, puntaje_total=cal.puntaje_total, nivel=cal.nivel, observaciones=cal.observaciones)

    return r
