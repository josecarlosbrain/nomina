"""M09 — Entidad Incapacidad."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID

from .exceptions import IbcInvalidoError, IncapacidadFechasInvalidasError


class TipoIncapacidad(str, Enum):
    ENFERMEDAD_GENERAL = "ENFERMEDAD_GENERAL"
    ACCIDENTE_TRABAJO = "ACCIDENTE_TRABAJO"
    ENFERMEDAD_LABORAL = "ENFERMEDAD_LABORAL"
    LICENCIA_MATERNIDAD = "LICENCIA_MATERNIDAD"
    LICENCIA_PATERNIDAD = "LICENCIA_PATERNIDAD"


class OrigenPago(str, Enum):
    EMPLEADOR = "EMPLEADOR"
    EPS = "EPS"
    ARL = "ARL"
    FONDO_PENSION = "FONDO_PENSION"


@dataclass
class Incapacidad:
    id: UUID
    vinculacion_id: UUID
    tipo: TipoIncapacidad
    fecha_inicio: date
    fecha_fin: date
    ibc: Decimal

    def __post_init__(self) -> None:
        if isinstance(self.ibc, float):
            raise TypeError("Incapacidad.ibc: float no permitido")
        if self.fecha_fin < self.fecha_inicio:
            raise IncapacidadFechasInvalidasError(
                f"fecha_fin {self.fecha_fin} < fecha_inicio {self.fecha_inicio}"
            )
        if Decimal(self.ibc) <= 0:
            raise IbcInvalidoError(f"ibc={self.ibc} debe ser > 0")

    def dias(self) -> int:
        return (self.fecha_fin - self.fecha_inicio).days + 1
