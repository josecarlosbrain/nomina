"""M17 — SQLAlchemy async repository para Periodo."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from datetime import date

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.periodo import EstadoPeriodo, Periodo, TipoPeriodo
from .orm_models import PeriodoModel


def _to_domain(row: PeriodoModel) -> Periodo:
    return Periodo(
        id=row.id,
        tenant_id=row.tenant_id,
        tipo_nomina_id=row.tipo_nomina_id,
        tipo=TipoPeriodo(row.tipo),
        fecha_inicio=row.fecha_inicio,
        fecha_fin=row.fecha_fin,
        estado=EstadoPeriodo(row.estado),
        autorizado_por=getattr(row, "autorizado_por", None),
        autorizado_at=getattr(row, "autorizado_at", None),
    )


class PeriodoRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, periodo: Periodo) -> Periodo:
        row = PeriodoModel(
            id=periodo.id,
            tenant_id=self._tenant_id,
            tipo_nomina_id=periodo.tipo_nomina_id,
            tipo=periodo.tipo.value,
            fecha_inicio=periodo.fecha_inicio,
            fecha_fin=periodo.fecha_fin,
            estado=periodo.estado.value,
        )
        self._s.add(row)
        await self._s.flush()
        return periodo

    async def get(self, periodo_id: UUID) -> Optional[Periodo]:
        stmt = select(PeriodoModel).where(
            PeriodoModel.id == periodo_id,
            PeriodoModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_domain(row) if row else None

    async def update_estado(self, periodo: Periodo) -> None:
        row = await self._s.get(PeriodoModel, periodo.id)
        if row is None:
            return
        row.estado = periodo.estado.value
        await self._s.flush()

    async def existe_traslape(
        self,
        tipo_nomina_id: "UUID",
        fecha_inicio: date,
        fecha_fin: date,
    ) -> bool:
        """Verifica si ya existe un período para el mismo tipo de nómina
        cuyas fechas se traslapen con el rango dado."""
        stmt = (
            select(PeriodoModel.id)
            .where(
                PeriodoModel.tenant_id == self._tenant_id,
                PeriodoModel.tipo_nomina_id == tipo_nomina_id,
                PeriodoModel.fecha_inicio <= fecha_fin,
                PeriodoModel.fecha_fin >= fecha_inicio,
            )
            .limit(1)
        )
        res = await self._s.execute(stmt)
        return res.scalar_one_or_none() is not None

    async def list_by_tipo_nomina(
        self, tipo_nomina_id: UUID, limit: int = 100
    ) -> list[Periodo]:
        stmt = (
            select(PeriodoModel)
            .where(
                PeriodoModel.tenant_id == self._tenant_id,
                PeriodoModel.tipo_nomina_id == tipo_nomina_id,
            )
            .order_by(PeriodoModel.fecha_inicio.desc())
            .limit(limit)
        )
        res = await self._s.execute(stmt)
        return [_to_domain(r) for r in res.scalars().all()]
