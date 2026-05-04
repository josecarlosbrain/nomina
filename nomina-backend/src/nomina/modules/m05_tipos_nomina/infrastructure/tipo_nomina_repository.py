"""M05 — Repository async para TipoNomina."""
from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.tipo_nomina import TipoNomina
from .orm_models import TipoNominaModel


class TipoNominaRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, t: TipoNomina) -> TipoNomina:
        row = TipoNominaModel(
            id=t.id,
            tenant_id=self._tenant_id,
            codigo=t.codigo,
            nombre=t.nombre,
            periodicidad=t.periodicidad,
            quincena_descuentos=t.quincena_descuentos,
        )
        self._s.add(row)
        await self._s.flush()
        return t

    async def list_all(self) -> list[TipoNomina]:
        stmt = select(TipoNominaModel).where(TipoNominaModel.tenant_id == self._tenant_id).order_by(TipoNominaModel.codigo)
        res = await self._s.execute(stmt)
        return [
            TipoNomina(
                id=r.id,
                tenant_id=r.tenant_id,
                codigo=r.codigo,
                nombre=r.nombre,
                periodicidad=r.periodicidad,
                quincena_descuentos=getattr(r, "quincena_descuentos", "SEGUNDA"),
            )
            for r in res.scalars().all()
        ]

    async def get(self, tipo_id: UUID) -> Optional[TipoNomina]:
        row = await self._s.get(TipoNominaModel, tipo_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        return TipoNomina(
            id=row.id,
            tenant_id=row.tenant_id,
            codigo=row.codigo,
            nombre=row.nombre,
            periodicidad=row.periodicidad,
        )
