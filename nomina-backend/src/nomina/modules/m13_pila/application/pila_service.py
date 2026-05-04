"""M13 — PilaService: genera planilla PILA consolidada por período."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import Iterable, Optional
from uuid import UUID

from .aportes_service import ResumenAportesEmpleado


@dataclass
class LineaPila:
    vinculacion_id: str
    documento: str
    tipo_cotizante: str
    novedad: Optional[str]
    ibc: Decimal
    salud_empleado: Decimal
    salud_empleador: Decimal
    pension_empleado: Decimal
    pension_empleador: Decimal
    arl: Decimal
    sena: Decimal
    icbf: Decimal
    ccf: Decimal

    def total(self) -> Decimal:
        return (
            self.salud_empleado + self.salud_empleador
            + self.pension_empleado + self.pension_empleador
            + self.arl + self.sena + self.icbf + self.ccf
        )


@dataclass
class PlanillaPila:
    periodo_id: UUID
    tipo_planilla: str  # 'E' empleador, 'N' nuevos, 'S' sector
    lineas: list[LineaPila] = field(default_factory=list)

    def total_aportes(self) -> Decimal:
        return sum((l.total() for l in self.lineas), Decimal("0"))


class PilaService:
    def generar_planilla(
        self,
        periodo_id: UUID,
        tipo_planilla: str,
        empleados: Iterable[tuple[str, str, ResumenAportesEmpleado]],
        tipo_cotizante_default: str = "01",
        novedad_default: Optional[str] = None,
    ) -> PlanillaPila:
        planilla = PlanillaPila(periodo_id=periodo_id, tipo_planilla=tipo_planilla)
        for vinc_id, doc, aportes in empleados:
            planilla.lineas.append(
                LineaPila(
                    vinculacion_id=vinc_id,
                    documento=doc,
                    tipo_cotizante=tipo_cotizante_default,
                    novedad=novedad_default,
                    ibc=aportes.ibc,
                    salud_empleado=aportes.salud_empleado,
                    salud_empleador=aportes.salud_empleador,
                    pension_empleado=aportes.pension_empleado,
                    pension_empleador=aportes.pension_empleador,
                    arl=aportes.arl,
                    sena=aportes.sena,
                    icbf=aportes.icbf,
                    ccf=aportes.ccf,
                )
            )
        return planilla
