"""Proceso de Selección — application service."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from ..domain.entities import (
    Convocatoria, CriterioEvaluacion, EstadoConvocatoria,
    EvaluacionPostulante, Postulante, RankingPostulante,
    TransicionConvocatoriaError,
)
from ..infrastructure.repository import (
    ConvocatoriaRepository, CriterioRepository,
    EvaluacionRepository, PostulanteRepository,
)


class SeleccionService:
    def __init__(
        self,
        conv_repo: ConvocatoriaRepository,
        post_repo: PostulanteRepository,
        crit_repo: CriterioRepository,
        eval_repo: EvaluacionRepository,
        tenant_id: UUID,
    ):
        self._conv = conv_repo
        self._post = post_repo
        self._crit = crit_repo
        self._eval = eval_repo
        self._tenant_id = tenant_id

    async def crear_convocatoria(self, data: dict) -> Convocatoria:
        entity = Convocatoria(id=uuid4(), tenant_id=self._tenant_id, **data)
        return await self._conv.save(entity)

    async def cambiar_estado(self, conv_id: UUID, nuevo: EstadoConvocatoria) -> Convocatoria:
        conv = await self._conv.get(conv_id)
        if not conv:
            raise ValueError("Convocatoria no encontrada")

        if nuevo == EstadoConvocatoria.EVALUACION:
            count = await self._post.count(conv_id)
            if count == 0:
                raise ValueError("No se puede pasar a evaluación sin postulantes")

        conv.cambiar_estado(nuevo)
        return await self._conv.update(conv)

    async def registrar_postulante(self, conv_id: UUID, data: dict) -> Postulante:
        conv = await self._conv.get(conv_id)
        if not conv:
            raise ValueError("Convocatoria no encontrada")
        if conv.estado in (EstadoConvocatoria.CERRADA, EstadoConvocatoria.CERRADA_DESIERTA):
            raise ValueError("No se pueden registrar postulantes en convocatoria cerrada")

        entity = Postulante(id=uuid4(), tenant_id=self._tenant_id, convocatoria_id=conv_id, **data)
        return await self._post.save(entity)

    async def listar_postulantes(self, conv_id: UUID) -> list[Postulante]:
        return await self._post.listar(conv_id)

    async def configurar_criterios(
        self, conv_id: UUID, criterios_data: list[dict],
    ) -> list[CriterioEvaluacion]:
        criterios = [
            CriterioEvaluacion(id=uuid4(), tenant_id=self._tenant_id, convocatoria_id=conv_id, **d)
            for d in criterios_data
        ]
        total_peso = sum(c.peso_porcentual for c in criterios)
        if total_peso != Decimal("100"):
            raise ValueError(f"Peso total de criterios debe ser 100%, actual: {total_peso}%")
        return await self._crit.save_many(criterios)

    async def evaluar_postulante(
        self, postulante_id: UUID, evaluaciones: list[dict],
    ) -> list[EvaluacionPostulante]:
        results = []
        for ev_data in evaluaciones:
            entity = EvaluacionPostulante(
                id=uuid4(), tenant_id=self._tenant_id,
                postulante_id=postulante_id, **ev_data,
            )
            results.append(await self._eval.save(entity))
        return results

    async def obtener_ranking(self, conv_id: UUID) -> list[RankingPostulante]:
        postulantes = await self._post.listar(conv_id)
        criterios = await self._crit.listar(conv_id)
        crit_map = {c.id: c for c in criterios}

        ranking = []
        for p in postulantes:
            evals = await self._eval.listar_por_postulante(p.id)
            total = Decimal("0")
            for ev in evals:
                crit = crit_map.get(ev.criterio_id)
                if crit and crit.puntaje_maximo > 0:
                    normalizado = (ev.puntaje / crit.puntaje_maximo) * crit.peso_porcentual
                    total += normalizado
            ranking.append(RankingPostulante(
                postulante_id=p.id, nombres=p.nombres, apellidos=p.apellidos,
                puntaje_total=total.quantize(Decimal("0.01")), posicion=0,
            ))

        ranking.sort(key=lambda r: r.puntaje_total, reverse=True)
        return [
            RankingPostulante(
                postulante_id=r.postulante_id, nombres=r.nombres,
                apellidos=r.apellidos, puntaje_total=r.puntaje_total,
                posicion=i + 1,
            )
            for i, r in enumerate(ranking)
        ]

    async def seleccionar_postulante(self, conv_id: UUID, postulante_id: UUID) -> Postulante:
        conv = await self._conv.get(conv_id)
        if not conv or conv.estado != EstadoConvocatoria.SELECCION:
            raise ValueError("Convocatoria debe estar en estado 'selección'")
        post = await self._post.get(postulante_id)
        if not post:
            raise ValueError("Postulante no encontrado")
        await self._post.marcar_seleccionado(postulante_id)
        post.seleccionado = True
        return post

    async def declarar_desierta(self, conv_id: UUID, motivo: str) -> Convocatoria:
        conv = await self._conv.get(conv_id)
        if not conv:
            raise ValueError("Convocatoria no encontrada")
        conv.cambiar_estado(EstadoConvocatoria.CERRADA_DESIERTA)
        return await self._conv.update(conv)
