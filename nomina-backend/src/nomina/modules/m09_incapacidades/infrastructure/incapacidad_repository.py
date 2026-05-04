"""M09 — Repository async para incapacidades."""
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.incapacidad_service import LiquidacionIncapacidad
from ..domain.incapacidad import Incapacidad, OrigenPago, TipoIncapacidad
from .orm_models import IncapacidadModel, TramoLiquidacionIncapacidadModel


def _to_domain(row: IncapacidadModel) -> Incapacidad:
    return Incapacidad(
        id=row.id,
        vinculacion_id=row.vinculacion_id,
        tipo=TipoIncapacidad(row.tipo),
        fecha_inicio=row.fecha_inicio,
        fecha_fin=row.fecha_fin,
        ibc=Decimal(row.ibc),
    )


def _to_dict(row: IncapacidadModel) -> dict:
    return {
        "id": row.id,
        "vinculacion_id": row.vinculacion_id,
        "periodo_id": row.periodo_id,
        "tipo": TipoIncapacidad(row.tipo),
        "fecha_inicio": row.fecha_inicio,
        "fecha_fin": row.fecha_fin,
        "ibc": Decimal(row.ibc),
        "origen_soporte": row.origen_soporte,
        "documento_url": row.documento_url,
        "documento_nombre": row.documento_nombre,
    }


class IncapacidadRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(
        self,
        inc: Incapacidad,
        periodo_id: UUID,
        origen_soporte: Optional[str] = None,
        documento_url: Optional[str] = None,
        documento_nombre: Optional[str] = None,
    ) -> dict:
        row = IncapacidadModel(
            id=inc.id,
            tenant_id=self._tenant_id,
            vinculacion_id=inc.vinculacion_id,
            periodo_id=periodo_id,
            tipo=inc.tipo.value,
            fecha_inicio=inc.fecha_inicio,
            fecha_fin=inc.fecha_fin,
            ibc=inc.ibc,
            origen_soporte=origen_soporte,
            documento_url=documento_url,
            documento_nombre=documento_nombre,
        )
        self._s.add(row)
        await self._s.flush()
        return _to_dict(row)

    async def get(self, incapacidad_id: UUID) -> Optional[Incapacidad]:
        stmt = select(IncapacidadModel).where(
            IncapacidadModel.id == incapacidad_id,
            IncapacidadModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_domain(row) if row else None

    async def get_dict(self, incapacidad_id: UUID) -> Optional[dict]:
        stmt = select(IncapacidadModel).where(
            IncapacidadModel.id == incapacidad_id,
            IncapacidadModel.tenant_id == self._tenant_id,
        )
        res = await self._s.execute(stmt)
        row = res.scalar_one_or_none()
        return _to_dict(row) if row else None

    async def list_by_vinculacion(self, vinculacion_id: UUID) -> list[dict]:
        stmt = (
            select(IncapacidadModel)
            .where(
                IncapacidadModel.tenant_id == self._tenant_id,
                IncapacidadModel.vinculacion_id == vinculacion_id,
            )
            .order_by(IncapacidadModel.fecha_inicio.desc())
        )
        res = await self._s.execute(stmt)
        return [_to_dict(r) for r in res.scalars().all()]

    async def list_all(self) -> list[dict]:
        stmt = (
            select(IncapacidadModel)
            .where(IncapacidadModel.tenant_id == self._tenant_id)
            .order_by(IncapacidadModel.fecha_inicio.desc())
        )
        res = await self._s.execute(stmt)
        return [_to_dict(r) for r in res.scalars().all()]

    async def add_liquidacion(self, liq: LiquidacionIncapacidad) -> None:
        for tramo in liq.tramos:
            row = TramoLiquidacionIncapacidadModel(
                id=uuid4(),
                tenant_id=self._tenant_id,
                incapacidad_id=liq.incapacidad_id,
                desde_dia=tramo.desde,
                hasta_dia=tramo.hasta,
                dias=tramo.dias,
                tarifa=tramo.tarifa,
                origen=tramo.origen.value,
                valor=tramo.valor,
            )
            self._s.add(row)
        await self._s.flush()
