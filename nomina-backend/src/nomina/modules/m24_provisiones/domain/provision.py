"""M24 — Entidades de dominio para provisiones mensuales de nómina.

Provisiones (causaciones) mensuales colombianas:
- Cesantías: 8.33% (CST Art. 249)
- Intereses sobre cesantías: 1% mensual (Ley 52/1975)
- Prima de servicios: 8.33% (CST Art. 306)
- Vacaciones: 4.17% (CST Art. 186)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID


class TipoProvision(str, Enum):
    CESANTIAS = "CESANTIAS"
    INTERESES_CESANTIAS = "INTERESES_CESANTIAS"
    PRIMA_SERVICIOS = "PRIMA_SERVICIOS"
    VACACIONES = "VACACIONES"


class EstadoProvision(str, Enum):
    CAUSADA = "CAUSADA"
    PAGADA = "PAGADA"
    LIQUIDADA = "LIQUIDADA"


@dataclass
class LineaProvision:
    vinculacion_id: UUID
    documento: str
    nombre: str
    salario_base: Decimal
    dias_laborados: int
    tipo: TipoProvision
    base_calculo: Decimal
    porcentaje: Decimal
    valor_causado: Decimal
    saldo_anterior: Decimal
    pagos_mes: Decimal
    nuevo_saldo: Decimal


@dataclass
class ProvisionMensual:
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    anio: int
    mes: int
    fecha_cierre: date
    lineas: list[LineaProvision] = field(default_factory=list)

    def total_causado(self) -> Decimal:
        return sum((l.valor_causado for l in self.lineas), Decimal("0"))

    def total_por_tipo(self, tipo: TipoProvision) -> Decimal:
        return sum((l.valor_causado for l in self.lineas if l.tipo == tipo), Decimal("0"))

    def saldos_por_tipo(self, tipo: TipoProvision) -> Decimal:
        return sum((l.nuevo_saldo for l in self.lineas if l.tipo == tipo), Decimal("0"))


class ProvisionError(Exception):
    pass
