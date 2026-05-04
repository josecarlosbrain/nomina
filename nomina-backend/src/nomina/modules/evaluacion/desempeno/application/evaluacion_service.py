"""Evaluación de Desempeño — application service."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from ..domain.entities import (
    CalificacionDesempeno, CompromisoLaboral, CompetenciaEvaluacion,
    EscalaCalificacion, EstadoPeriodoEval, EvidenciaCompromiso,
    PeriodoEvaluacion, PesosInvalidosError, TransicionPeriodoError,
    calcular_puntaje_total,
)
from ..infrastructure.repository import (
    CalificacionRepository, CompromisoRepository, CompetenciaEvalRepository,
    EvidenciaRepository, PeriodoEvalRepository,
)


class EvaluacionService:
    def __init__(
        self,
        periodo_repo: PeriodoEvalRepository,
        compromiso_repo: CompromisoRepository,
        evidencia_repo: EvidenciaRepository,
        comp_eval_repo: CompetenciaEvalRepository,
        calificacion_repo: CalificacionRepository,
        tenant_id: UUID,
    ):
        self._periodos = periodo_repo
        self._compromisos = compromiso_repo
        self._evidencias = evidencia_repo
        self._comp_eval = comp_eval_repo
        self._calificaciones = calificacion_repo
        self._tid = tenant_id

    # ── Períodos ───────────────────────────────────────────────

    async def crear_periodo(self, data: dict, escalas_data: list[dict] | None = None) -> PeriodoEvaluacion:
        escalas = []
        if escalas_data:
            escalas = [
                EscalaCalificacion(id=uuid4(), periodo_id=uuid4(), **ed)
                for ed in escalas_data
            ]
        periodo = PeriodoEvaluacion(id=uuid4(), tenant_id=self._tid, escalas=escalas, **data)
        for esc in periodo.escalas:
            esc.periodo_id = periodo.id
        return await self._periodos.save(periodo)

    async def cambiar_estado_periodo(self, periodo_id: UUID, estado: EstadoPeriodoEval) -> PeriodoEvaluacion:
        periodo = await self._periodos.get(periodo_id)
        if not periodo:
            raise ValueError("Período no encontrado")
        periodo.cambiar_estado(estado)
        return await self._periodos.update(periodo)

    async def configurar_pesos(self, periodo_id: UUID, compromisos: Decimal, competencias: Decimal) -> PeriodoEvaluacion:
        periodo = await self._periodos.get(periodo_id)
        if not periodo:
            raise ValueError("Período no encontrado")
        periodo.configurar_pesos(compromisos, competencias)
        return await self._periodos.update(periodo)

    # ── Compromisos ────────────────────────────────────────────

    async def concertar_compromisos(
        self, periodo_id: UUID, vinculacion_id: UUID, compromisos_data: list[dict],
    ) -> list[CompromisoLaboral]:
        total_peso = sum(Decimal(str(c["peso_porcentual"])) for c in compromisos_data)
        if total_peso != Decimal("100"):
            raise PesosInvalidosError(f"Pesos deben sumar 100%, actual: {total_peso}%")

        compromisos = [
            CompromisoLaboral(
                id=uuid4(), tenant_id=self._tid, periodo_id=periodo_id,
                vinculacion_id=vinculacion_id, **cd,
            )
            for cd in compromisos_data
        ]
        return await self._compromisos.save_many(compromisos)

    async def registrar_seguimiento(
        self, compromiso_id: UUID, avance: Decimal, observaciones: str,
    ) -> CompromisoLaboral:
        compromisos = await self._compromisos.listar(uuid4(), uuid4())  # need to get by id
        # Simplified: get compromiso directly
        from ..infrastructure.orm import CompromisoLaboralModel
        row = await self._compromisos._s.get(CompromisoLaboralModel, compromiso_id)
        if not row:
            raise ValueError("Compromiso no encontrado")
        row.avance_porcentual = avance
        row.observaciones_seguimiento = observaciones
        await self._compromisos._s.flush()
        return CompromisoLaboral(
            id=row.id, tenant_id=row.tenant_id, periodo_id=row.periodo_id,
            vinculacion_id=row.vinculacion_id, descripcion=row.descripcion,
            peso_porcentual=row.peso_porcentual, meta=row.meta,
            avance_porcentual=row.avance_porcentual,
            observaciones_seguimiento=row.observaciones_seguimiento,
        )

    async def registrar_evidencia(
        self, compromiso_id: UUID, descripcion: str, adjunto_key: Optional[str] = None,
    ) -> EvidenciaCompromiso:
        entity = EvidenciaCompromiso(
            id=uuid4(), tenant_id=self._tid, compromiso_id=compromiso_id,
            descripcion=descripcion, adjunto_key=adjunto_key,
        )
        return await self._evidencias.save(entity)

    # ── Competencias ───────────────────────────────────────────

    async def evaluar_competencias(
        self, periodo_id: UUID, vinculacion_id: UUID, evaluaciones: list[dict],
    ) -> list[CompetenciaEvaluacion]:
        entities = [
            CompetenciaEvaluacion(
                id=uuid4(), tenant_id=self._tid, periodo_id=periodo_id,
                vinculacion_id=vinculacion_id, **ev,
            )
            for ev in evaluaciones
        ]
        return await self._comp_eval.save_many(entities)

    # ── Calificación ───────────────────────────────────────────

    async def calificar(
        self, periodo_id: UUID, vinculacion_id: UUID, observaciones: str,
        evaluador_id: Optional[UUID] = None,
    ) -> CalificacionDesempeno:
        periodo = await self._periodos.get(periodo_id)
        if not periodo:
            raise ValueError("Período no encontrado")

        compromisos = await self._compromisos.listar(periodo_id, vinculacion_id)
        if not compromisos:
            raise ValueError("No hay compromisos concertados")

        comp_evals = await self._comp_eval.listar(periodo_id, vinculacion_id)

        puntaje_comp, puntaje_compet, total = calcular_puntaje_total(
            compromisos, comp_evals, periodo.peso_compromisos, periodo.peso_competencias,
        )

        nivel = periodo.asignar_nivel(total)

        calificacion = CalificacionDesempeno(
            id=uuid4(), tenant_id=self._tid, periodo_id=periodo_id,
            vinculacion_id=vinculacion_id, puntaje_compromisos=puntaje_comp,
            puntaje_competencias=puntaje_compet, puntaje_total=total,
            nivel=nivel, observaciones=observaciones, evaluador_id=evaluador_id,
        )
        return await self._calificaciones.save(calificacion)

    async def obtener_calificacion(
        self, periodo_id: UUID, vinculacion_id: UUID,
    ) -> Optional[CalificacionDesempeno]:
        return await self._calificaciones.get(periodo_id, vinculacion_id)
