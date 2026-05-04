"""M03 — Encargo (titular asignado temporalmente a otro cargo)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID

from .exceptions import EncargoFechaInvalidaError, TransicionEncargoInvalidaError


class EstadoEncargo(str, Enum):
    VIGENTE = "VIGENTE"
    FINALIZADO = "FINALIZADO"
    REVOCADO = "REVOCADO"


@dataclass
class Encargo:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    cargo_titular_id: UUID
    cargo_encargo_id: UUID
    fecha_inicio: date
    fecha_fin: date
    acto_administrativo: str
    estado: EstadoEncargo = EstadoEncargo.VIGENTE
    motivo_revocacion: Optional[str] = None

    def __post_init__(self):
        if self.fecha_fin < self.fecha_inicio:
            raise EncargoFechaInvalidaError(
                f"fecha_fin {self.fecha_fin} < fecha_inicio {self.fecha_inicio}"
            )

    def dias(self) -> int:
        return (self.fecha_fin - self.fecha_inicio).days + 1

    def finalizar(self) -> None:
        if self.estado != EstadoEncargo.VIGENTE:
            raise TransicionEncargoInvalidaError(
                f"No se puede finalizar desde {self.estado.value}"
            )
        self.estado = EstadoEncargo.FINALIZADO

    def revocar(self, motivo: str) -> None:
        if self.estado != EstadoEncargo.VIGENTE:
            raise TransicionEncargoInvalidaError(
                f"No se puede revocar desde {self.estado.value}"
            )
        self.estado = EstadoEncargo.REVOCADO
        self.motivo_revocacion = motivo
