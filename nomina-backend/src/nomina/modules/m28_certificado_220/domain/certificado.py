"""M28 — Certificado de Ingresos y Retenciones Formulario 220 DIAN.

Base legal: Art. 378 ET, Resolución DIAN vigente (casillas 37-94 del F220).
Plazo: 31 de marzo del año siguiente (Decreto anual de plazos DIAN).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID


DIA_LIMITE_EXPEDICION_MES = 3
DIA_LIMITE_EXPEDICION = 31


class Certificado220Error(ValueError):
    pass


class ExpedicionFueraDePlazoError(Certificado220Error):
    pass


@dataclass
class Empleador220:
    nit: str
    dv: str
    razon_social: str
    direccion: str
    ciudad_codigo: str


@dataclass
class Trabajador220:
    documento: str
    tipo_documento: str  # CC, CE, PP
    nombre: str
    direccion: str
    ciudad_codigo: str


@dataclass
class Certificado220:
    """Formulario 220 DIAN — casillas principales del año gravable."""
    id: UUID
    tenant_id: UUID
    anio_gravable: int
    empleador: Empleador220
    trabajador: Trabajador220
    fecha_expedicion: date
    # Casillas numeradas — ingresos
    pagos_salarios: Decimal = Decimal("0")                # c37
    pagos_honorarios: Decimal = Decimal("0")              # c38
    pagos_servicios: Decimal = Decimal("0")               # c39
    pagos_comisiones: Decimal = Decimal("0")              # c40
    pagos_prestaciones_sociales: Decimal = Decimal("0")   # c41
    pagos_viaticos: Decimal = Decimal("0")                # c42
    pagos_gastos_representacion: Decimal = Decimal("0")   # c43
    pagos_pensiones: Decimal = Decimal("0")               # c44
    otros_pagos: Decimal = Decimal("0")                   # c45
    cesantias_intereses_pagados: Decimal = Decimal("0")   # c46
    # Rentas exentas / deducciones
    aportes_obligatorios_salud: Decimal = Decimal("0")    # c51
    aportes_obligatorios_pension: Decimal = Decimal("0")  # c52
    aportes_voluntarios_afc: Decimal = Decimal("0")       # c53
    aportes_voluntarios_pension: Decimal = Decimal("0")   # c54
    # Retención
    valor_retencion_practicada: Decimal = Decimal("0")    # c87

    def total_ingresos_brutos(self) -> Decimal:
        return (
            self.pagos_salarios
            + self.pagos_honorarios
            + self.pagos_servicios
            + self.pagos_comisiones
            + self.pagos_prestaciones_sociales
            + self.pagos_viaticos
            + self.pagos_gastos_representacion
            + self.pagos_pensiones
            + self.otros_pagos
            + self.cesantias_intereses_pagados
        )

    def total_aportes_y_exentos(self) -> Decimal:
        return (
            self.aportes_obligatorios_salud
            + self.aportes_obligatorios_pension
            + self.aportes_voluntarios_afc
            + self.aportes_voluntarios_pension
        )

    def __post_init__(self) -> None:
        limite = date(self.anio_gravable + 1, DIA_LIMITE_EXPEDICION_MES, DIA_LIMITE_EXPEDICION)
        if self.fecha_expedicion > limite:
            raise ExpedicionFueraDePlazoError(
                f"F220 {self.anio_gravable}: expedido {self.fecha_expedicion} > límite {limite}"
            )
