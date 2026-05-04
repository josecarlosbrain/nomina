"""M22 — SesionEmpleado."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID


class EstadoVinculacionPortal(str, Enum):
    ACTIVA = "ACTIVA"
    SUSPENDIDA = "SUSPENDIDA"
    TERMINADA = "TERMINADA"


@dataclass
class SesionEmpleado:
    tenant_id: UUID
    vinculacion_id: UUID
    estado: EstadoVinculacionPortal
    fecha_retiro: Optional[date] = None
