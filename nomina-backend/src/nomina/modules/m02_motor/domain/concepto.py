"""M02 — Entidad Concepto y catálogo de tipos."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID

from .exceptions import (
    AutoReferenciaError,
    ConceptoInmutableError,
    PriorityFueraDeRangoError,
)


class TipoConcepto(str, Enum):
    DEVENGO_SALARIAL = "DEVENGO_SALARIAL"
    DEVENGO_NO_SALARIAL = "DEVENGO_NO_SALARIAL"
    HORA_EXTRA = "HORA_EXTRA"
    PRESTACION = "PRESTACION"
    DEDUCCION_OBLIGATORIA = "DEDUCCION_OBLIGATORIA"
    DEDUCCION_AUTORIZADA = "DEDUCCION_AUTORIZADA"
    APORTE_EMPLEADOR = "APORTE_EMPLEADOR"
    EMBARGO = "EMBARGO"
    LIBRANZA = "LIBRANZA"
    NETO = "NETO"


class GrupoConcepto(str, Enum):
    DEVENGOS = "DEVENGOS"
    HORAS_EXTRAS = "HORAS_EXTRAS"
    SEGURIDAD_SOCIAL = "SEGURIDAD_SOCIAL"
    APORTES_EMPLEADOR = "APORTES_EMPLEADOR"
    PARAFISCALES = "PARAFISCALES"
    RETENCION = "RETENCION"
    DEDUCCIONES = "DEDUCCIONES"
    PRESTACIONES = "PRESTACIONES"
    OTROS = "OTROS"


PRIORITY_RANGES: dict[TipoConcepto, tuple[int, int]] = {
    TipoConcepto.DEVENGO_SALARIAL: (100, 199),
    TipoConcepto.DEVENGO_NO_SALARIAL: (200, 299),
    TipoConcepto.HORA_EXTRA: (300, 399),
    TipoConcepto.PRESTACION: (400, 499),
    TipoConcepto.DEDUCCION_OBLIGATORIA: (500, 699),
    TipoConcepto.APORTE_EMPLEADOR: (500, 699),
    TipoConcepto.DEDUCCION_AUTORIZADA: (700, 799),
    TipoConcepto.EMBARGO: (800, 899),
    TipoConcepto.LIBRANZA: (700, 799),
    TipoConcepto.NETO: (1000, 1000),
}


@dataclass
class Concepto:
    id: UUID
    tenant_id: UUID
    concept_code: str
    concept_name: str
    tipo: TipoConcepto
    formula: str
    depends_on: list[str]
    priority: int
    rounding_rule: str
    is_salary_factor: bool
    enters_ibc: bool
    enters_parafiscal_base: bool
    is_taxable: bool
    legal_basis: str
    vigencia_desde: date
    vigencia_hasta: Optional[date]
    applies_to_nomina_types: list[str]
    grupo: str = "OTROS"
    _used_in_close: bool = field(default=False, repr=False)

    def __post_init__(self):
        lo, hi = PRIORITY_RANGES[self.tipo]
        if not (lo <= self.priority <= hi):
            raise PriorityFueraDeRangoError(
                f"priority {self.priority} fuera de rango {lo}-{hi} para {self.tipo.value}"
            )
        if self.concept_code in self.depends_on:
            raise AutoReferenciaError(f"{self.concept_code} no puede depender de sí mismo")
        if self.vigencia_hasta and self.vigencia_hasta <= self.vigencia_desde:
            raise ValueError("vigencia_hasta debe ser posterior a vigencia_desde")

    def marcar_usado_en_cierre(self) -> None:
        self._used_in_close = True

    def actualizar_formula(self, nueva: str) -> None:
        if self._used_in_close:
            raise ConceptoInmutableError(
                f"{self.concept_code} usado en período cerrado — crear nueva vigencia"
            )
        self.formula = nueva

    def aplica_a_nomina(self, codigo: str) -> bool:
        return codigo in self.applies_to_nomina_types
