"""Entidad — SQLAlchemy async repository."""
from __future__ import annotations
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import Entidad
from .orm import EntidadInstModel

class EntidadRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: Entidad) -> Entidad:
        m = EntidadInstModel(id=e.id, tenant_id=e.tenant_id, nit=e.nit, razon_social=e.razon_social, representante_legal=e.representante_legal, direccion=e.direccion, telefono=e.telefono, email=e.email, logo_key=e.logo_key)
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[Entidad]:
        row = await self._s.get(EntidadInstModel, id)
        return _to(row) if row else None

    async def update(self, e: Entidad) -> Entidad:
        row = await self._s.get(EntidadInstModel, e.id)
        if row:
            for f in ("nit", "razon_social", "representante_legal", "direccion", "telefono", "email", "logo_key"):
                setattr(row, f, getattr(e, f))
            await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID) -> list[Entidad]:
        q = select(EntidadInstModel).where(EntidadInstModel.tenant_id == tenant_id).order_by(EntidadInstModel.razon_social)
        rows = (await self._s.execute(q)).scalars().all()
        return [_to(r) for r in rows]

def _to(r: EntidadInstModel) -> Entidad:
    return Entidad(id=r.id, tenant_id=r.tenant_id, nit=r.nit, razon_social=r.razon_social, representante_legal=r.representante_legal, direccion=r.direccion, telefono=r.telefono, email=r.email, logo_key=r.logo_key)
