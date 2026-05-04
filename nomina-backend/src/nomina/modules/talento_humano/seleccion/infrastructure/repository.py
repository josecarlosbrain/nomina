"""Selección — SQLAlchemy async repositories."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    Convocatoria, CriterioEvaluacion, EstadoConvocatoria,
    EvaluacionPostulante, Postulante, RankingPostulante,
)
from .orm import (
    ConvocatoriaModel, CriterioEvaluacionModel,
    EvaluacionPostulanteModel, PostulanteModel,
)


class ConvocatoriaRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: Convocatoria) -> Convocatoria:
        m = ConvocatoriaModel(
            id=e.id, tenant_id=e.tenant_id, cargo_id=e.cargo_id,
            dependencia_id=e.dependencia_id, requisitos_texto=e.requisitos_texto,
            fecha_apertura=e.fecha_apertura, fecha_cierre=e.fecha_cierre,
            estado=e.estado.value,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[Convocatoria]:
        row = await self._s.get(ConvocatoriaModel, id)
        if not row:
            return None
        return Convocatoria(
            id=row.id, tenant_id=row.tenant_id, cargo_id=row.cargo_id,
            dependencia_id=row.dependencia_id, requisitos_texto=row.requisitos_texto,
            fecha_apertura=row.fecha_apertura, fecha_cierre=row.fecha_cierre,
            estado=EstadoConvocatoria(row.estado),
        )

    async def update(self, e: Convocatoria) -> Convocatoria:
        row = await self._s.get(ConvocatoriaModel, e.id)
        if row:
            row.estado = e.estado.value
            await self._s.flush()
        return e

    async def listar(self, estado: Optional[EstadoConvocatoria] = None) -> list[Convocatoria]:
        q = select(ConvocatoriaModel)
        if estado:
            q = q.where(ConvocatoriaModel.estado == estado.value)
        q = q.order_by(ConvocatoriaModel.fecha_apertura.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [Convocatoria(
            id=r.id, tenant_id=r.tenant_id, cargo_id=r.cargo_id,
            dependencia_id=r.dependencia_id, requisitos_texto=r.requisitos_texto,
            fecha_apertura=r.fecha_apertura, fecha_cierre=r.fecha_cierre,
            estado=EstadoConvocatoria(r.estado),
        ) for r in rows]


class PostulanteRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: Postulante) -> Postulante:
        m = PostulanteModel(
            id=e.id, tenant_id=e.tenant_id, convocatoria_id=e.convocatoria_id,
            cedula=e.cedula, nombres=e.nombres, apellidos=e.apellidos,
            email=e.email, telefono=e.telefono, es_interno=e.es_interno,
            seleccionado=e.seleccionado,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[Postulante]:
        row = await self._s.get(PostulanteModel, id)
        if not row:
            return None
        return _post_to_domain(row)

    async def listar(self, convocatoria_id: UUID) -> list[Postulante]:
        q = select(PostulanteModel).where(
            PostulanteModel.convocatoria_id == convocatoria_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [_post_to_domain(r) for r in rows]

    async def marcar_seleccionado(self, id: UUID) -> None:
        row = await self._s.get(PostulanteModel, id)
        if row:
            row.seleccionado = True
            await self._s.flush()

    async def count(self, convocatoria_id: UUID) -> int:
        from sqlalchemy import func
        q = select(func.count()).select_from(PostulanteModel).where(
            PostulanteModel.convocatoria_id == convocatoria_id,
        )
        return (await self._s.execute(q)).scalar() or 0


class CriterioRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save_many(self, criterios: list[CriterioEvaluacion]) -> list[CriterioEvaluacion]:
        for c in criterios:
            m = CriterioEvaluacionModel(
                id=c.id, tenant_id=c.tenant_id, convocatoria_id=c.convocatoria_id,
                nombre=c.nombre, peso_porcentual=c.peso_porcentual, puntaje_maximo=c.puntaje_maximo,
            )
            self._s.add(m)
        await self._s.flush()
        return criterios

    async def listar(self, convocatoria_id: UUID) -> list[CriterioEvaluacion]:
        q = select(CriterioEvaluacionModel).where(
            CriterioEvaluacionModel.convocatoria_id == convocatoria_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [CriterioEvaluacion(
            id=r.id, tenant_id=r.tenant_id, convocatoria_id=r.convocatoria_id,
            nombre=r.nombre, peso_porcentual=r.peso_porcentual, puntaje_maximo=r.puntaje_maximo,
        ) for r in rows]


class EvaluacionRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: EvaluacionPostulante) -> EvaluacionPostulante:
        m = EvaluacionPostulanteModel(
            id=e.id, tenant_id=e.tenant_id, postulante_id=e.postulante_id,
            criterio_id=e.criterio_id, puntaje=e.puntaje, observaciones=e.observaciones,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar_por_postulante(self, postulante_id: UUID) -> list[EvaluacionPostulante]:
        q = select(EvaluacionPostulanteModel).where(
            EvaluacionPostulanteModel.postulante_id == postulante_id,
        )
        rows = (await self._s.execute(q)).scalars().all()
        return [EvaluacionPostulante(
            id=r.id, tenant_id=r.tenant_id, postulante_id=r.postulante_id,
            criterio_id=r.criterio_id, puntaje=r.puntaje, observaciones=r.observaciones,
        ) for r in rows]


def _post_to_domain(r: PostulanteModel) -> Postulante:
    return Postulante(
        id=r.id, tenant_id=r.tenant_id, convocatoria_id=r.convocatoria_id,
        cedula=r.cedula, nombres=r.nombres, apellidos=r.apellidos,
        email=r.email, telefono=r.telefono, es_interno=r.es_interno,
        seleccionado=r.seleccionado,
    )
