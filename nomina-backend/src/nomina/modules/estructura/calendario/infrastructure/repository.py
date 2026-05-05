"""Calendario — SQLAlchemy async repository."""
from __future__ import annotations

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import AmbitoFestivo, CalendarioFestivo, EventoInstitucional, TipoEvento
from .orm import CalendarioFestivoModel, EventoInstitucionalModel


class FestivoRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: CalendarioFestivo) -> CalendarioFestivo:
        m = CalendarioFestivoModel(id=e.id, tenant_id=e.tenant_id, fecha=e.fecha, nombre=e.nombre, ambito=e.ambito.value, anio=e.anio, sede_id=e.sede_id, activo=e.activo)
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID, anio: int, sede_id: Optional[UUID] = None) -> list[CalendarioFestivo]:
        q = select(CalendarioFestivoModel).where(CalendarioFestivoModel.tenant_id == tenant_id, CalendarioFestivoModel.anio == anio, CalendarioFestivoModel.activo.is_(True))
        if sede_id:
            q = q.where((CalendarioFestivoModel.sede_id == sede_id) | CalendarioFestivoModel.sede_id.is_(None))
        else:
            q = q.where(CalendarioFestivoModel.sede_id.is_(None))
        q = q.order_by(CalendarioFestivoModel.fecha)
        rows = (await self._s.execute(q)).scalars().all()
        return [CalendarioFestivo(id=r.id, tenant_id=r.tenant_id, fecha=r.fecha, nombre=r.nombre, ambito=AmbitoFestivo(r.ambito), anio=r.anio, sede_id=r.sede_id, activo=r.activo) for r in rows]

    async def save_many(self, festivos: list[CalendarioFestivo]) -> int:
        for f in festivos:
            m = CalendarioFestivoModel(id=f.id, tenant_id=f.tenant_id, fecha=f.fecha, nombre=f.nombre, ambito=f.ambito.value, anio=f.anio, sede_id=f.sede_id, activo=f.activo)
            self._s.add(m)
        await self._s.flush()
        return len(festivos)


class EventoRepository:
    def __init__(self, s: AsyncSession):
        self._s = s

    async def save(self, e: EventoInstitucional) -> EventoInstitucional:
        m = EventoInstitucionalModel(id=e.id, tenant_id=e.tenant_id, nombre=e.nombre, fecha=e.fecha, tipo=e.tipo.value, descripcion=e.descripcion, aplica_como_no_laborable=e.aplica_como_no_laborable)
        self._s.add(m)
        await self._s.flush()
        return e

    async def listar(self, tenant_id: UUID, anio: int) -> list[EventoInstitucional]:
        from datetime import date
        q = select(EventoInstitucionalModel).where(EventoInstitucionalModel.tenant_id == tenant_id)
        q = q.where(EventoInstitucionalModel.fecha >= date(anio, 1, 1), EventoInstitucionalModel.fecha <= date(anio, 12, 31))
        q = q.order_by(EventoInstitucionalModel.fecha)
        rows = (await self._s.execute(q)).scalars().all()
        return [EventoInstitucional(id=r.id, tenant_id=r.tenant_id, nombre=r.nombre, fecha=r.fecha, tipo=TipoEvento(r.tipo), descripcion=r.descripcion, aplica_como_no_laborable=r.aplica_como_no_laborable) for r in rows]
