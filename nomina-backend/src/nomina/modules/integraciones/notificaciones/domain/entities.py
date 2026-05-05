"""Notificaciones — domain entities."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID

class TipoNotificacion(str, Enum):
    VENCIMIENTO = "vencimiento"
    APROBACION_PENDIENTE = "aprobacion_pendiente"
    NUEVA_ASIGNACION = "nueva_asignacion"
    EVALUACION = "evaluacion"
    DOTACION = "dotacion"
    INFORMATIVA = "informativa"

@dataclass
class Notificacion:
    id: UUID
    tenant_id: UUID
    destinatario_id: UUID
    tipo: TipoNotificacion
    mensaje: str
    referencia: Optional[str] = None  # "situacion_admin:uuid", "evaluacion:uuid"
    leida: bool = False
    created_at: Optional[datetime] = None
