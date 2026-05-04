"""M08 — Repository async para vacaciones."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..domain.vacaciones import (
    EstadoSolicitud,
    SaldoVacaciones,
    SolicitudVacaciones,
)
from .orm_models import SaldoVacacionesModel, SolicitudVacacionesModel


def _saldo_to_domain(row: SaldoVacacionesModel) -> SaldoVacaciones:
    return SaldoVacaciones(
        vinculacion_id=row.vinculacion_id,
        dias_disponibles=Decimal(row.dias_disponibles),
    )


class VacacionesRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def get_or_create_saldo(
        self, vinculacion_id: UUID, dias_iniciales: Decimal = Decimal("0")
    ) -> SaldoVacaciones:
        stmt = select(SaldoVacacionesModel).where(
            SaldoVacacionesModel.tenant_id == self._tenant_id,
            SaldoVacacionesModel.vinculacion_id == vinculacion_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            row = SaldoVacacionesModel(
                id=uuid4(),
                tenant_id=self._tenant_id,
                vinculacion_id=vinculacion_id,
                dias_disponibles=dias_iniciales,
            )
            self._s.add(row)
            await self._s.flush()
        return _saldo_to_domain(row)

    async def update_saldo(self, saldo: SaldoVacaciones) -> None:
        stmt = select(SaldoVacacionesModel).where(
            SaldoVacacionesModel.tenant_id == self._tenant_id,
            SaldoVacacionesModel.vinculacion_id == saldo.vinculacion_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            return
        row.dias_disponibles = saldo.dias_disponibles
        await self._s.flush()

    async def add_solicitud(self, solicitud: SolicitudVacaciones) -> UUID:
        row = SolicitudVacacionesModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            vinculacion_id=solicitud.vinculacion_id,
            fecha_inicio=solicitud.fecha_inicio,
            fecha_fin=solicitud.fecha_fin,
            fecha_pago=solicitud.fecha_pago,
            dias_habiles=solicitud.dias_habiles,
            estado=solicitud.estado.value,
        )
        self._s.add(row)
        await self._s.flush()
        return row.id

    async def update_estado_solicitud(
        self, solicitud_id: UUID, estado: EstadoSolicitud
    ) -> None:
        row = await self._s.get(SolicitudVacacionesModel, solicitud_id)
        if row is None or row.tenant_id != self._tenant_id:
            return
        row.estado = estado.value
        await self._s.flush()

    async def get_solicitud(self, solicitud_id: UUID) -> Optional[SolicitudVacacionesModel]:
        row = await self._s.get(SolicitudVacacionesModel, solicitud_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        return row

    async def list_solicitudes(self) -> list[SolicitudVacacionesModel]:
        stmt = (
            select(SolicitudVacacionesModel)
            .where(SolicitudVacacionesModel.tenant_id == self._tenant_id)
            .order_by(SolicitudVacacionesModel.created_at.desc())
        )
        res = await self._s.execute(stmt)
        return list(res.scalars().all())

    async def delete_solicitud(self, solicitud_id: UUID) -> bool:
        row = await self.get_solicitud(solicitud_id)
        if row is None:
            return False
        await self._s.delete(row)
        await self._s.flush()
        return True
