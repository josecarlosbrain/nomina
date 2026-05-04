"""M08 — Entidades de Vacaciones."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID


class EstadoSolicitud(str, Enum):
    SOLICITADA = "SOLICITADA"
    APROBADA = "APROBADA"
    DISFRUTADA = "DISFRUTADA"
    CANCELADA = "CANCELADA"


@dataclass
class SaldoVacaciones:
    vinculacion_id: UUID
    dias_disponibles: Decimal = Decimal("0")


@dataclass
class SolicitudVacaciones:
    vinculacion_id: UUID
    fecha_inicio: date
    fecha_fin: date
    fecha_pago: date
    dias_habiles: int
    estado: EstadoSolicitud = EstadoSolicitud.SOLICITADA
