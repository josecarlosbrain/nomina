"""M33 --- Dominio de Tramites (EPS/Incapacidad tracking)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID


class TipoTramite(str, Enum):
    REEMBOLSO_INCAPACIDAD_EPS = "REEMBOLSO_INCAPACIDAD_EPS"
    REEMBOLSO_INCAPACIDAD_ARL = "REEMBOLSO_INCAPACIDAD_ARL"
    REEMBOLSO_LICENCIA_MATERNIDAD = "REEMBOLSO_LICENCIA_MATERNIDAD"
    PAGO_CESANTIAS_PARCIAL = "PAGO_CESANTIAS_PARCIAL"
    AUTORIZACION_CESANTIAS_MINTRABAJO = "AUTORIZACION_CESANTIAS_MINTRABAJO"
    CONCILIACION_DEUDA_EPS = "CONCILIACION_DEUDA_EPS"
    CONCILIACION_DEUDA_AFP = "CONCILIACION_DEUDA_AFP"
    OTRO = "OTRO"


class EstadoTramite(str, Enum):
    RADICADO = "RADICADO"
    EN_PROCESO = "EN_PROCESO"
    APROBADO = "APROBADO"
    RECHAZADO = "RECHAZADO"
    PAGADO = "PAGADO"
    VENCIDO = "VENCIDO"


@dataclass
class Tramite:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    tipo: TipoTramite
    entidad: str  # EPS name, ARL name, etc.
    radicado: str  # filing number
    fecha_radicacion: date
    valor_reclamado: Decimal
    valor_reconocido: Decimal | None
    estado: EstadoTramite
    fecha_vencimiento: date | None  # deadline for entity response
    observaciones: str
    incapacidad_id: UUID | None  # link to M09 incapacidad if applicable
    creado_at: datetime
    actualizado_at: datetime | None = None


class TramiteError(Exception):
    pass
