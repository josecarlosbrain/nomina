"""Competencias — SQLAlchemy async repository."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import Competencia, TipoCompetencia
from .orm import CompetenciaModel


class CompetenciaRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: Competencia) -> Competencia:
        m = CompetenciaModel(
            id=e.id, tenant_id=e.tenant_id, nombre=e.nombre,
            descripcion=e.descripcion, tipo=e.tipo.value,
            nivel_jerarquico=e.nivel_jerarquico, activo=e.activo,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[Competencia]:
        row = await self._s.get(CompetenciaModel, id)
        return _to_domain(row) if row else None

    async def update(self, e: Competencia) -> Competencia:
        row = await self._s.get(CompetenciaModel, e.id)
        if row:
            row.nombre = e.nombre
            row.descripcion = e.descripcion
            row.tipo = e.tipo.value
            row.nivel_jerarquico = e.nivel_jerarquico
            row.activo = e.activo
            await self._s.flush()
        return e

    async def listar(
        self, tenant_id: UUID, tipo: Optional[TipoCompetencia] = None, nivel: Optional[str] = None,
    ) -> list[Competencia]:
        q = select(CompetenciaModel).where(
            CompetenciaModel.tenant_id == tenant_id,
            CompetenciaModel.activo.is_(True),
        )
        if tipo:
            q = q.where(CompetenciaModel.tipo == tipo.value)
        if nivel:
            q = q.where(CompetenciaModel.nivel_jerarquico == nivel)
        q = q.order_by(CompetenciaModel.nombre)
        rows = (await self._s.execute(q)).scalars().all()
        return [_to_domain(r) for r in rows]

    async def delete(self, id: UUID) -> None:
        row = await self._s.get(CompetenciaModel, id)
        if row:
            row.activo = False
            await self._s.flush()


def _to_domain(r: CompetenciaModel) -> Competencia:
    return Competencia(
        id=r.id, tenant_id=r.tenant_id, nombre=r.nombre,
        descripcion=r.descripcion, tipo=TipoCompetencia(r.tipo),
        nivel_jerarquico=r.nivel_jerarquico, activo=r.activo,
    )
