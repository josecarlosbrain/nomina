"""M13 — Repository async para PILA."""
from __future__ import annotations

from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from ..application.pila_service import PlanillaPila
from .orm_models import LineaPilaModel, PlanillaPilaModel


class PilaRepository:
    def __init__(self, session: AsyncSession, tenant_id: UUID) -> None:
        self._s = session
        self._tenant_id = tenant_id

    async def add_planilla(self, planilla: PlanillaPila) -> UUID:
        planilla_id = uuid4()
        prow = PlanillaPilaModel(
            id=planilla_id,
            tenant_id=self._tenant_id,
            periodo_id=planilla.periodo_id,
            tipo_planilla=planilla.tipo_planilla,
            total_aportes=planilla.total_aportes(),
            estado="GENERADA",
        )
        self._s.add(prow)
        await self._s.flush()
        for linea in planilla.lineas:
            try:
                vinc_uuid = UUID(str(linea.vinculacion_id))
            except (ValueError, AttributeError):
                vinc_uuid = uuid4()
            self._s.add(
                LineaPilaModel(
                    id=uuid4(),
                    tenant_id=self._tenant_id,
                    planilla_id=planilla_id,
                    vinculacion_id=vinc_uuid,
                    tipo_cotizante=linea.tipo_cotizante,
                    novedad=linea.novedad,
                    ibc=linea.ibc,
                    salud_empleado=linea.salud_empleado,
                    salud_empleador=linea.salud_empleador,
                    pension_empleado=linea.pension_empleado,
                    pension_empleador=linea.pension_empleador,
                    arl=linea.arl,
                    sena=linea.sena,
                    icbf=linea.icbf,
                    ccf=linea.ccf,
                )
            )
        await self._s.flush()
        return planilla_id
