"""Planta de Cargos — SQLAlchemy async repositories."""
from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..domain.entities import ClasificacionEmpleo, GradoSalarial, NaturalezaEmpleo, NomenclaturaDafp
from .orm import ClasificacionEmpleoModel, GradoSalarialModel, NomenclaturaDafpModel

class GradoSalarialRepository:
    def __init__(self, s: AsyncSession):
        self._s = s
    async def save(self, e: GradoSalarial) -> GradoSalarial:
        m = GradoSalarialModel(id=e.id, tenant_id=e.tenant_id, nivel=e.nivel, grado=e.grado, denominacion=e.denominacion, asignacion_basica=e.asignacion_basica, vigencia_desde=e.vigencia_desde)
        self._s.add(m)
        await self._s.flush()
        return e
    async def listar(self, tenant_id: UUID, vigencia: Optional[date] = None) -> list[GradoSalarial]:
        q = select(GradoSalarialModel).where(GradoSalarialModel.tenant_id == tenant_id)
        if vigencia:
            q = q.where(GradoSalarialModel.vigencia_desde <= vigencia)
        q = q.order_by(GradoSalarialModel.nivel, GradoSalarialModel.grado)
        rows = (await self._s.execute(q)).scalars().all()
        return [GradoSalarial(id=r.id, tenant_id=r.tenant_id, nivel=r.nivel, grado=r.grado, denominacion=r.denominacion, asignacion_basica=r.asignacion_basica, vigencia_desde=r.vigencia_desde) for r in rows]

class ClasificacionRepository:
    def __init__(self, s: AsyncSession):
        self._s = s
    async def save(self, e: ClasificacionEmpleo) -> ClasificacionEmpleo:
        m = ClasificacionEmpleoModel(id=e.id, tenant_id=UUID(int=0), codigo=e.codigo, nombre=e.nombre, naturaleza=e.naturaleza.value)
        self._s.add(m)
        await self._s.flush()
        return e
    async def listar(self, tenant_id: UUID) -> list[ClasificacionEmpleo]:
        q = select(ClasificacionEmpleoModel).where(ClasificacionEmpleoModel.tenant_id == tenant_id)
        rows = (await self._s.execute(q)).scalars().all()
        return [ClasificacionEmpleo(id=r.id, codigo=r.codigo, nombre=r.nombre, naturaleza=NaturalezaEmpleo(r.naturaleza)) for r in rows]

class NomenclaturaDafpRepository:
    def __init__(self, s: AsyncSession):
        self._s = s
    async def save_many(self, items: list[NomenclaturaDafp]) -> int:
        for e in items:
            m = NomenclaturaDafpModel(id=e.id, tenant_id=e.tenant_id, codigo=e.codigo, denominacion=e.denominacion, nivel=e.nivel)
            self._s.add(m)
        await self._s.flush()
        return len(items)
    async def listar(self, tenant_id: UUID) -> list[NomenclaturaDafp]:
        q = select(NomenclaturaDafpModel).where(NomenclaturaDafpModel.tenant_id == tenant_id).order_by(NomenclaturaDafpModel.codigo)
        rows = (await self._s.execute(q)).scalars().all()
        return [NomenclaturaDafp(id=r.id, tenant_id=r.tenant_id, codigo=r.codigo, denominacion=r.denominacion, nivel=r.nivel) for r in rows]
