"""Evaluación de Desempeño — SQLAlchemy async repositories."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    CalificacionDesempeno, CompromisoLaboral, CompetenciaEvaluacion,
    EscalaCalificacion, EstadoPeriodoEval, EvidenciaCompromiso, PeriodoEvaluacion,
)
from .orm import (
    CalificacionDesempenoModel, CompromisoLaboralModel, CompetenciaEvaluacionModel,
    EscalaCalificacionModel, EvidenciaCompromisoModel, PeriodoEvaluacionModel,
)


class PeriodoEvalRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: PeriodoEvaluacion) -> PeriodoEvaluacion:
        m = PeriodoEvaluacionModel(
            id=e.id, tenant_id=e.tenant_id, nombre=e.nombre,
            fecha_inicio=e.fecha_inicio, fecha_fin=e.fecha_fin,
            estado=e.estado.value, peso_compromisos=e.peso_compromisos,
            peso_competencias=e.peso_competencias,
        )
        self._s.add(m)
        for esc in e.escalas:
            em = EscalaCalificacionModel(
                id=esc.id, tenant_id=e.tenant_id, periodo_id=e.id,
                nombre=esc.nombre, rango_min=esc.rango_min, rango_max=esc.rango_max,
            )
            self._s.add(em)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[PeriodoEvaluacion]:
        row = await self._s.get(PeriodoEvaluacionModel, id)
        if not row:
            return None
        eq = select(EscalaCalificacionModel).where(EscalaCalificacionModel.periodo_id == id)
        esc_rows = (await self._s.execute(eq)).scalars().all()
        escalas = [EscalaCalificacion(id=e.id, periodo_id=e.periodo_id, nombre=e.nombre, rango_min=e.rango_min, rango_max=e.rango_max) for e in esc_rows]
        return PeriodoEvaluacion(
            id=row.id, tenant_id=row.tenant_id, nombre=row.nombre,
            fecha_inicio=row.fecha_inicio, fecha_fin=row.fecha_fin,
            estado=EstadoPeriodoEval(row.estado), peso_compromisos=row.peso_compromisos,
            peso_competencias=row.peso_competencias, escalas=escalas,
        )

    async def update(self, e: PeriodoEvaluacion) -> PeriodoEvaluacion:
        row = await self._s.get(PeriodoEvaluacionModel, e.id)
        if row:
            row.estado = e.estado.value
            row.peso_compromisos = e.peso_compromisos
            row.peso_competencias = e.peso_competencias
            await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID) -> list[PeriodoEvaluacion]:
        q = select(PeriodoEvaluacionModel).where(PeriodoEvaluacionModel.tenant_id == tenant_id).order_by(PeriodoEvaluacionModel.fecha_inicio.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [PeriodoEvaluacion(
            id=r.id, tenant_id=r.tenant_id, nombre=r.nombre,
            fecha_inicio=r.fecha_inicio, fecha_fin=r.fecha_fin,
            estado=EstadoPeriodoEval(r.estado), peso_compromisos=r.peso_compromisos,
            peso_competencias=r.peso_competencias,
        ) for r in rows]


class CompromisoRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save_many(self, compromisos: list[CompromisoLaboral]) -> list[CompromisoLaboral]:
        for c in compromisos:
            m = CompromisoLaboralModel(
                id=c.id, tenant_id=c.tenant_id, periodo_id=c.periodo_id,
                vinculacion_id=c.vinculacion_id, descripcion=c.descripcion,
                peso_porcentual=c.peso_porcentual, meta=c.meta, indicador=c.indicador,
            )
            self._s.add(m)
        await self._s.flush()
        return compromisos

    async def listar(self, periodo_id: UUID, vinculacion_id: UUID) -> list[CompromisoLaboral]:
        q = select(CompromisoLaboralModel).where(
            CompromisoLaboralModel.periodo_id == periodo_id,
            CompromisoLaboralModel.vinculacion_id == vinculacion_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [CompromisoLaboral(
            id=r.id, tenant_id=r.tenant_id, periodo_id=r.periodo_id,
            vinculacion_id=r.vinculacion_id, descripcion=r.descripcion,
            peso_porcentual=r.peso_porcentual, meta=r.meta, indicador=r.indicador,
            avance_porcentual=r.avance_porcentual, observaciones_seguimiento=r.observaciones_seguimiento,
            resultado_puntaje=r.resultado_puntaje, observaciones_resultado=r.observaciones_resultado,
        ) for r in rows]

    async def update(self, c: CompromisoLaboral) -> CompromisoLaboral:
        row = await self._s.get(CompromisoLaboralModel, c.id)
        if row:
            row.avance_porcentual = c.avance_porcentual
            row.observaciones_seguimiento = c.observaciones_seguimiento
            row.resultado_puntaje = c.resultado_puntaje
            row.observaciones_resultado = c.observaciones_resultado
            await self._s.flush()
        return c


class EvidenciaRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: EvidenciaCompromiso) -> EvidenciaCompromiso:
        m = EvidenciaCompromisoModel(id=e.id, tenant_id=e.tenant_id, compromiso_id=e.compromiso_id, descripcion=e.descripcion, adjunto_key=e.adjunto_key)
        self._s.add(m)
        await self._s.flush()
        return e


class CompetenciaEvalRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save_many(self, evals: list[CompetenciaEvaluacion]) -> list[CompetenciaEvaluacion]:
        for e in evals:
            m = CompetenciaEvaluacionModel(
                id=e.id, tenant_id=e.tenant_id, periodo_id=e.periodo_id,
                vinculacion_id=e.vinculacion_id, competencia_id=e.competencia_id,
                puntaje=e.puntaje, observaciones=e.observaciones,
            )
            self._s.add(m)
        await self._s.flush()
        return evals

    async def listar(self, periodo_id: UUID, vinculacion_id: UUID) -> list[CompetenciaEvaluacion]:
        q = select(CompetenciaEvaluacionModel).where(
            CompetenciaEvaluacionModel.periodo_id == periodo_id,
            CompetenciaEvaluacionModel.vinculacion_id == vinculacion_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [CompetenciaEvaluacion(
            id=r.id, tenant_id=r.tenant_id, periodo_id=r.periodo_id,
            vinculacion_id=r.vinculacion_id, competencia_id=r.competencia_id,
            puntaje=r.puntaje, observaciones=r.observaciones,
        ) for r in rows]


class CalificacionRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: CalificacionDesempeno) -> CalificacionDesempeno:
        m = CalificacionDesempenoModel(
            id=e.id, tenant_id=e.tenant_id, periodo_id=e.periodo_id,
            vinculacion_id=e.vinculacion_id, puntaje_compromisos=e.puntaje_compromisos,
            puntaje_competencias=e.puntaje_competencias, puntaje_total=e.puntaje_total,
            nivel=e.nivel, observaciones=e.observaciones, evaluador_id=e.evaluador_id,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, periodo_id: UUID, vinculacion_id: UUID) -> Optional[CalificacionDesempeno]:
        q = select(CalificacionDesempenoModel).where(
            CalificacionDesempenoModel.periodo_id == periodo_id,
            CalificacionDesempenoModel.vinculacion_id == vinculacion_id,
        )
        row = (await self._s.execute(q)).scalars().first()
        if not row:
            return None
        return CalificacionDesempeno(
            id=row.id, tenant_id=row.tenant_id, periodo_id=row.periodo_id,
            vinculacion_id=row.vinculacion_id, puntaje_compromisos=row.puntaje_compromisos,
            puntaje_competencias=row.puntaje_competencias, puntaje_total=row.puntaje_total,
            nivel=row.nivel, observaciones=row.observaciones, evaluador_id=row.evaluador_id,
        )
