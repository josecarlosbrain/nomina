"""M18 — Portal B2B para Operadoras de Libranza (Ley 1527/2012).

Permite a las operadoras:
- Consultar cupo disponible de un empleado.
- Radicar nuevas libranzas con autorización firmada.
- Consultar estado de descuentos por período.
- Descargar reportes de recaudo mensual.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


SESION_DURACION_MIN = 60
DIAS_VALIDEZ_API_KEY = 365


class OperadoraEstado(str, Enum):
    ACTIVA = "ACTIVA"
    SUSPENDIDA = "SUSPENDIDA"
    INACTIVA = "INACTIVA"


class PortalError(ValueError):
    pass


@dataclass
class OperadoraLibranza:
    id: UUID
    nit: str
    codigo_runeol: str  # Registro Único Nacional de Entidades Operadoras
    razon_social: str
    email_contacto: str
    estado: OperadoraEstado = OperadoraEstado.ACTIVA
    inscrita_superfinanciera: bool = False
    fecha_inscripcion_runeol: date | None = None

    def __post_init__(self) -> None:
        if not self.codigo_runeol:
            raise PortalError("RUNEOL obligatorio Ley 1527/2012")


@dataclass
class ApiKey:
    id: UUID
    operadora_id: UUID
    key_hash: str  # sha256 del token
    fecha_emision: datetime
    fecha_expiracion: datetime
    revocada: bool = False

    def vigente(self, ahora: datetime) -> bool:
        return not self.revocada and ahora < self.fecha_expiracion


@dataclass
class ConsultaCupoRequest:
    empleado_documento: str
    operadora_id: UUID
    monto_mensual: Decimal
    plazo_meses: int


@dataclass
class ConsultaCupoResponse:
    empleado_documento: str
    tiene_cupo: bool
    cupo_disponible: Decimal
    neto_actual: Decimal
    motivo: str = ""
