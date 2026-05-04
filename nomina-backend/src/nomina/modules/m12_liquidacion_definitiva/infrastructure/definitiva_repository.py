"""M12 — Repository async."""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..application.definitiva_service import ResumenDefinitiva
from ..application.dian_xml_service import DocumentoNominaElectronica
from .orm_models import DianNominaElectronicaModel, LiquidacionDefinitivaModel


class DefinitivaRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add(self, resumen: ResumenDefinitiva, causal: str) -> UUID:
        row = LiquidacionDefinitivaModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            vinculacion_id=resumen.vinculacion_id,
            fecha_ingreso=resumen.fecha_ingreso,
            fecha_retiro=resumen.fecha_retiro,
            causal=causal,
            dias_trabajados=resumen.dias_trabajados,
            salario_base_liquidacion=resumen.salario_base_liquidacion,
            cesantias=resumen.cesantias,
            intereses_cesantias=resumen.intereses_cesantias,
            prima_servicios=resumen.prima_servicios,
            vacaciones=resumen.vacaciones,
            indemnizacion_moratoria=resumen.indemnizacion_moratoria,
            total=resumen.total,
        )
        self._s.add(row)
        await self._s.flush()
        return row.id

    async def get(self, liquidacion_id: UUID) -> Optional[LiquidacionDefinitivaModel]:
        row = await self._s.get(LiquidacionDefinitivaModel, liquidacion_id)
        if row is None or row.tenant_id != self._tenant_id:
            return None
        return row

    async def next_consecutivo(self) -> int:
        stmt = select(func.count(DianNominaElectronicaModel.id)).where(
            DianNominaElectronicaModel.tenant_id == self._tenant_id
        )
        res = await self._s.execute(stmt)
        return int(res.scalar_one() or 0) + 1

    async def add_dian_doc(
        self, liquidacion_id: UUID, doc: DocumentoNominaElectronica
    ) -> UUID:
        row = DianNominaElectronicaModel(
            id=uuid4(),
            tenant_id=self._tenant_id,
            liquidacion_id=liquidacion_id,
            numero=doc.numero,
            cune=doc.cune,
            fecha_generacion=datetime.fromisoformat(doc.fecha_generacion),
            xml=doc.xml,
            estado_dian="PENDIENTE",
        )
        self._s.add(row)
        await self._s.flush()
        return row.id
