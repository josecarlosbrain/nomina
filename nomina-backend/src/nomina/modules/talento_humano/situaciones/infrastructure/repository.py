"""Situaciones Administrativas — SQLAlchemy async repository."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.entities import (
    EstadoSituacion,
    SituacionAdministrativa,
    TipoSituacion,
)
from .orm import SituacionAdministrativaModel


class SituacionRepository:
    def __init__(self, session: AsyncSession):
        self._s = session

    async def save(self, e: SituacionAdministrativa) -> SituacionAdministrativa:
        m = SituacionAdministrativaModel(
            id=e.id, tenant_id=e.tenant_id, vinculacion_id=e.vinculacion_id,
            tipo=e.tipo.value, fecha_inicio=e.fecha_inicio, fecha_fin=e.fecha_fin,
            acto_administrativo=e.acto_administrativo, motivo=e.motivo,
            decreto_ref=e.decreto_ref, estado=e.estado.value,
        )
        self._s.add(m)
        await self._s.flush()
        return e

    async def get(self, id: UUID) -> Optional[SituacionAdministrativa]:
        row = await self._s.get(SituacionAdministrativaModel, id)
        return _to_domain(row) if row else None

    async def update(self, e: SituacionAdministrativa) -> SituacionAdministrativa:
        row = await self._s.get(SituacionAdministrativaModel, e.id)
        if row:
            row.estado = e.estado.value
            row.acto_administrativo = e.acto_administrativo
            row.motivo = e.motivo
            row.fecha_fin = e.fecha_fin
            await self._s.flush()
        return e

    async def listar_por_empleado(
        self,
        vinculacion_id: UUID,
        tipo: Optional[TipoSituacion] = None,
        estado: Optional[EstadoSituacion] = None,
    ) -> list[SituacionAdministrativa]:
        q = select(SituacionAdministrativaModel).where(
            SituacionAdministrativaModel.vinculacion_id == vinculacion_id,
        )
        if tipo:
            q = q.where(SituacionAdministrativaModel.tipo == tipo.value)
        if estado:
            q = q.where(SituacionAdministrativaModel.estado == estado.value)
        q = q.order_by(SituacionAdministrativaModel.fecha_inicio.desc())
        rows = (await self._s.execute(q)).scalars().all()
        return [_to_domain(r) for r in rows]

    async def listar_activas(self) -> list[SituacionAdministrativa]:
        q = select(SituacionAdministrativaModel).where(
            SituacionAdministrativaModel.estado == EstadoSituacion.ACTIVA.value,
        ).order_by(SituacionAdministrativaModel.fecha_fin.asc().nullslast())
        rows = (await self._s.execute(q)).scalars().all()
        return [_to_domain(r) for r in rows]

    async def buscar_solapamiento(
        self,
        vinculacion_id: UUID,
        fecha_inicio: date,
        fecha_fin: Optional[date],
        excluir_id: Optional[UUID] = None,
    ) -> list[SituacionAdministrativa]:
        fin = fecha_fin or date(9999, 12, 31)
        q = select(SituacionAdministrativaModel).where(
            SituacionAdministrativaModel.vinculacion_id == vinculacion_id,
            SituacionAdministrativaModel.estado.in_([
                EstadoSituacion.SOLICITADA.value,
                EstadoSituacion.APROBADA.value,
                EstadoSituacion.ACTIVA.value,
            ]),
            SituacionAdministrativaModel.fecha_inicio <= fin,
            and_(
                SituacionAdministrativaModel.fecha_fin.is_not(None),
                SituacionAdministrativaModel.fecha_fin >= fecha_inicio,
            ) | SituacionAdministrativaModel.fecha_fin.is_(None),
        )
        if excluir_id:
            q = q.where(SituacionAdministrativaModel.id != excluir_id)
        rows = (await self._s.execute(q)).scalars().all()
        return [_to_domain(r) for r in rows]

    async def proximas_a_vencer(self, dias: int = 15) -> list[SituacionAdministrativa]:
        hoy = date.today()
        from datetime import timedelta
        limite = hoy + timedelta(days=dias)
        q = select(SituacionAdministrativaModel).where(
            SituacionAdministrativaModel.estado == EstadoSituacion.ACTIVA.value,
            SituacionAdministrativaModel.fecha_fin.is_not(None),
            SituacionAdministrativaModel.fecha_fin <= limite,
            SituacionAdministrativaModel.fecha_fin >= hoy,
        ).order_by(SituacionAdministrativaModel.fecha_fin.asc())
        rows = (await self._s.execute(q)).scalars().all()
        return [_to_domain(r) for r in rows]


def _to_domain(r: SituacionAdministrativaModel) -> SituacionAdministrativa:
    return SituacionAdministrativa(
        id=r.id, tenant_id=r.tenant_id, vinculacion_id=r.vinculacion_id,
        tipo=TipoSituacion(r.tipo), fecha_inicio=r.fecha_inicio,
        fecha_fin=r.fecha_fin, acto_administrativo=r.acto_administrativo,
        motivo=r.motivo, decreto_ref=r.decreto_ref,
        estado=EstadoSituacion(r.estado),
    )
