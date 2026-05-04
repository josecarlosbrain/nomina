"""M20 — Mesada Pensional Dividida (Ley 100/1993, pensiones compartidas y sustituciones).

Casos:
- Pensión compartida: parte a cargo del empleador + parte a cargo del fondo.
- Sustitución pensional: división entre cónyuge/compañero(a) permanente e hijos
  (art. 47 Ley 100, Ley 797/2003).
- Orden de prelación: cónyuge 50% + hijos 50% ; si no hay cónyuge, hijos 100%.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class TipoMesada(str, Enum):
    VITALICIA = "VITALICIA"
    COMPARTIDA = "COMPARTIDA"       # empleador + fondo
    SUSTITUCION = "SUSTITUCION"     # causante fallecido


class TipoBeneficiario(str, Enum):
    TITULAR = "TITULAR"
    CONYUGE = "CONYUGE"
    HIJO_MENOR = "HIJO_MENOR"
    HIJO_INVALIDO = "HIJO_INVALIDO"
    HIJO_ESTUDIANTE = "HIJO_ESTUDIANTE"  # 18-25
    PADRES = "PADRES"


class MesadaInvalidaError(ValueError):
    pass


def _r(d: Decimal) -> Decimal:
    return d.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


@dataclass
class Beneficiario:
    documento: str
    nombre: str
    tipo: TipoBeneficiario
    porcentaje: Decimal  # 0..1
    vigente: bool = True


@dataclass
class CuotaMesada:
    beneficiario_documento: str
    beneficiario_nombre: str
    valor: Decimal
    parte: str  # EMPLEADOR | FONDO | SUSTITUCION


@dataclass
class PagoMesada:
    id: UUID
    tenant_id: UUID
    periodo: str  # "2026-02"
    tipo: TipoMesada
    valor_total: Decimal
    cuotas: list[CuotaMesada] = field(default_factory=list)

    def suma_cuotas(self) -> Decimal:
        return sum((c.valor for c in self.cuotas), start=Decimal("0"))
