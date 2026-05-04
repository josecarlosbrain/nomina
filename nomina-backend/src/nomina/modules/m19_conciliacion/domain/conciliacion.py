"""M19 — Conciliación de Parafiscales y Seguridad Social.

Compara lo liquidado en nómina vs. PILA vs. extractos de operadores
(SENA, ICBF, CajaCompensación, EPS, AFP, ARL).
Diferencias > tolerancia generan partidas conciliatorias.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


TOLERANCIA_PESOS = Decimal("100")  # diferencia por redondeo aceptable


class EstadoConciliacion(str, Enum):
    ABIERTA = "ABIERTA"
    CUADRADA = "CUADRADA"
    CON_DIFERENCIAS = "CON_DIFERENCIAS"
    CERRADA = "CERRADA"


class TipoOperador(str, Enum):
    SALUD = "SALUD"
    PENSION = "PENSION"
    ARL = "ARL"
    CAJA = "CAJA"
    SENA = "SENA"
    ICBF = "ICBF"


class ConciliacionError(ValueError):
    pass


@dataclass
class SaldoLiquidado:
    operador: str
    tipo: TipoOperador
    valor_nomina: Decimal        # lo que arrojó el motor
    valor_pila: Decimal          # lo reportado en PILA
    valor_extracto: Decimal      # lo exigido por el operador


@dataclass
class PartidaConciliatoria:
    id: UUID
    concepto: str
    operador: str
    tipo: TipoOperador
    valor: Decimal  # positivo: favor operador ; negativo: favor entidad
    origen: str     # NOMINA_VS_PILA | PILA_VS_EXTRACTO | NOMINA_VS_EXTRACTO
    resuelta: bool = False


@dataclass
class Conciliacion:
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    fecha_cierre: date
    estado: EstadoConciliacion = EstadoConciliacion.ABIERTA
    saldos: list[SaldoLiquidado] = field(default_factory=list)
    partidas: list[PartidaConciliatoria] = field(default_factory=list)

    def cerrar(self) -> None:
        if self.estado not in (EstadoConciliacion.CUADRADA, EstadoConciliacion.CON_DIFERENCIAS):
            raise ConciliacionError("solo CUADRADA o CON_DIFERENCIAS puede cerrarse")
        sin_resolver = [p for p in self.partidas if not p.resuelta]
        if sin_resolver:
            raise ConciliacionError(
                f"{len(sin_resolver)} partidas sin resolver — no se puede cerrar"
            )
        self.estado = EstadoConciliacion.CERRADA
