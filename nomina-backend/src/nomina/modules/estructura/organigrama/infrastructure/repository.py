"""Organigrama — SQLAlchemy async repository."""
from __future__ import annotations
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import Dependencia, NivelDependencia
from .orm import DependenciaModel

class DependenciaRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: Dependencia) -> Dependencia:
        m = DependenciaModel(id=e.id, tenant_id=e.tenant_id, nombre=e.nombre, codigo=e.codigo, sigla=e.sigla, nivel=e.nivel.value, tipo=e.tipo, parent_id=e.parent_id, centro_costo_id=e.centro_costo_id, sede_id=e.sede_id, responsable_vinc_id=e.responsable_vinc_id, estado=e.estado, orden=e.orden)
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[Dependencia]:
        row = await self._s.get(DependenciaModel, id)
        return _to(row) if row else None

    async def update(self, e: Dependencia) -> Dependencia:
        row = await self._s.get(DependenciaModel, e.id)
        if row:
            for f in ("nombre", "codigo", "sigla", "tipo", "parent_id", "centro_costo_id", "sede_id", "responsable_vinc_id", "estado", "orden"):
                val = getattr(e, f)
                if f == "nivel":
                    val = val.value
                setattr(row, f, val)
            row.nivel = e.nivel.value
            await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID) -> list[Dependencia]:
        q = select(DependenciaModel).where(DependenciaModel.tenant_id == tenant_id).order_by(DependenciaModel.orden)
        rows = (await self._s.execute(q)).scalars().all()
        return [_to(r) for r in rows]

    async def hijos(self, parent_id: UUID) -> list[Dependencia]:
        q = select(DependenciaModel).where(DependenciaModel.parent_id == parent_id).order_by(DependenciaModel.orden)
        rows = (await self._s.execute(q)).scalars().all()
        return [_to(r) for r in rows]

    async def sin_responsable(self, tenant_id: UUID) -> list[Dependencia]:
        q = select(DependenciaModel).where(DependenciaModel.tenant_id == tenant_id, DependenciaModel.responsable_vinc_id.is_(None))
        rows = (await self._s.execute(q)).scalars().all()
        return [_to(r) for r in rows]

    async def delete(self, id: UUID) -> None:
        row = await self._s.get(DependenciaModel, id)
        if row:
            await self._s.delete(row)
            await self._s.flush()

def _to(r: DependenciaModel) -> Dependencia:
    return Dependencia(id=r.id, tenant_id=r.tenant_id, nombre=r.nombre, codigo=r.codigo, sigla=r.sigla, nivel=NivelDependencia(r.nivel), tipo=r.tipo, parent_id=r.parent_id, centro_costo_id=r.centro_costo_id, sede_id=r.sede_id, responsable_vinc_id=r.responsable_vinc_id, estado=r.estado, orden=r.orden)
