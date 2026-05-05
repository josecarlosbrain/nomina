"""Sedes — SQLAlchemy async repository."""
from __future__ import annotations
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import Sede, TipoSede
from .orm import SedeModel

class SedeRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: Sede) -> Sede:
        m = SedeModel(id=e.id, tenant_id=e.tenant_id, nombre=e.nombre, tipo=e.tipo.value, direccion=e.direccion, ciudad=e.ciudad, departamento=e.departamento, telefono=e.telefono, centro_costo_id=e.centro_costo_id, activa=e.activa)
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[Sede]:
        row = await self._s.get(SedeModel, id)
        return _to(row) if row else None

    async def update(self, e: Sede) -> Sede:
        row = await self._s.get(SedeModel, e.id)
        if row:
            for f in ("nombre", "tipo", "direccion", "ciudad", "departamento", "telefono", "centro_costo_id", "activa"):
                val = getattr(e, f)
                if f == "tipo":
                    val = val.value
                setattr(row, f, val)
            await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID, activas: bool = True) -> list[Sede]:
        q = select(SedeModel).where(SedeModel.tenant_id == tenant_id)
        if activas:
            q = q.where(SedeModel.activa.is_(True))
        q = q.order_by(SedeModel.nombre)
        rows = (await self._s.execute(q)).scalars().all()
        return [_to(r) for r in rows]

def _to(r: SedeModel) -> Sede:
    return Sede(id=r.id, tenant_id=r.tenant_id, nombre=r.nombre, tipo=TipoSede(r.tipo), direccion=r.direccion, ciudad=r.ciudad, departamento=r.departamento, telefono=r.telefono, centro_costo_id=r.centro_costo_id, activa=r.activa)
