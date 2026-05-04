"""M04 — Historia Laboral: SegmentoHistoria + HistoriaLaboral.

Reglas:
- `dias()` es INCLUSIVO: (fecha_fin - fecha_inicio).days + 1 (p. ej. 1-ene a 31-ene = 31).
- Segmento vigente (fecha_fin=None) cierra en `hasta_fecha` recibido.
- HistoriaLaboral ordena cronológicamente y rechaza solapamientos.
- TipoSegmento.LICENCIA_NO_REMUNERADA NO es computable ni continuo.
- VACACIONES e INCAPACIDAD sí cuentan como continuidad laboral.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID

from .exceptions import SegmentosSolapadosError


class TipoSegmento(str, Enum):
    LABORADO = "LABORADO"
    VACACIONES = "VACACIONES"
    INCAPACIDAD = "INCAPACIDAD"
    LICENCIA_REMUNERADA = "LICENCIA_REMUNERADA"
    LICENCIA_NO_REMUNERADA = "LICENCIA_NO_REMUNERADA"
    SUSPENSION = "SUSPENSION"
    ENCARGO = "ENCARGO"


# Tipos que SÍ son computables para tiempo de servicio y continuidad
COMPUTABLES: frozenset[TipoSegmento] = frozenset({
    TipoSegmento.LABORADO,
    TipoSegmento.VACACIONES,
    TipoSegmento.INCAPACIDAD,
    TipoSegmento.LICENCIA_REMUNERADA,
    TipoSegmento.ENCARGO,
})


@dataclass
class SegmentoHistoria:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    tipo: TipoSegmento
    fecha_inicio: date
    fecha_fin: Optional[date]
    observacion: str = ""

    def __post_init__(self):
        if self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError(
                f"fecha_fin ({self.fecha_fin}) < fecha_inicio ({self.fecha_inicio})"
            )

    def efectiva_fin(self, hasta_fecha: Optional[date]) -> date:
        if self.fecha_fin is not None:
            return self.fecha_fin
        if hasta_fecha is None:
            raise ValueError("segmento vigente requiere hasta_fecha")
        return hasta_fecha

    def dias(self, hasta_fecha: Optional[date]) -> int:
        fin = self.efectiva_fin(hasta_fecha)
        return (fin - self.fecha_inicio).days + 1

    def es_computable(self) -> bool:
        return self.tipo in COMPUTABLES


@dataclass
class HistoriaLaboral:
    segmentos: list[SegmentoHistoria] = field(default_factory=list)

    def __post_init__(self):
        self.segmentos = sorted(self.segmentos, key=lambda s: s.fecha_inicio)
        for a, b in zip(self.segmentos, self.segmentos[1:]):
            a_fin = a.fecha_fin if a.fecha_fin is not None else date.max
            if b.fecha_inicio <= a_fin:
                raise SegmentosSolapadosError(
                    f"Segmentos solapados: {a.fecha_inicio}..{a_fin} vs "
                    f"{b.fecha_inicio}..{b.fecha_fin}"
                )
