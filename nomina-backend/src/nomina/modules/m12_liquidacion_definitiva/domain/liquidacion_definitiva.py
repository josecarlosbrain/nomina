"""M12 — Entidades de liquidación definitiva."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID


class CausalRetiro(str, Enum):
    RENUNCIA = "RENUNCIA"
    DESPIDO_JUSTO = "DESPIDO_JUSTO"
    DESPIDO_INJUSTO = "DESPIDO_INJUSTO"
    MUTUO_ACUERDO = "MUTUO_ACUERDO"
    PENSION = "PENSION"
    FIN_CONTRATO = "FIN_CONTRATO"


@dataclass
class LiquidacionDefinitiva:
    vinculacion_id: UUID
    fecha_ingreso: date
    fecha_retiro: date
    causal: CausalRetiro
