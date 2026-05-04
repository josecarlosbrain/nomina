"""M32 --- Dominio de Novedades Pendientes entre periodos."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID


class TipoNovedad(str, Enum):
    INGRESO = "INGRESO"
    RETIRO = "RETIRO"
    CAMBIO_CARGO = "CAMBIO_CARGO"
    CAMBIO_SALARIO = "CAMBIO_SALARIO"
    CAMBIO_EPS = "CAMBIO_EPS"
    CAMBIO_AFP = "CAMBIO_AFP"
    CAMBIO_BANCO = "CAMBIO_BANCO"
    LICENCIA = "LICENCIA"
    SUSPENSION = "SUSPENSION"
    ENCARGO = "ENCARGO"
    EMBARGO_NUEVO = "EMBARGO_NUEVO"
    LIBRANZA_NUEVA = "LIBRANZA_NUEVA"
    INCAPACIDAD = "INCAPACIDAD"
    VACACIONES = "VACACIONES"
    AUMENTO_RETROACTIVO = "AUMENTO_RETROACTIVO"
    OTRO = "OTRO"


class EstadoNovedad(str, Enum):
    PENDIENTE = "PENDIENTE"
    APLICADA = "APLICADA"
    RECHAZADA = "RECHAZADA"
    DIFERIDA = "DIFERIDA"  # carried to next period


@dataclass
class Novedad:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID | None  # null for global novelties
    tipo: TipoNovedad
    descripcion: str
    periodo_origen_id: UUID  # period where it was created
    periodo_aplicacion_id: UUID | None  # period where it should be applied
    estado: EstadoNovedad
    valor: Decimal | None  # monetary value if applicable
    fecha_efectiva: date | None
    creado_por: str
    creado_at: datetime
    aplicado_at: datetime | None = None
    motivo_rechazo: str | None = None

    def aplicar(self) -> None:
        if self.estado != EstadoNovedad.PENDIENTE:
            raise NovedadError(f"No se puede aplicar novedad en estado {self.estado}")
        self.estado = EstadoNovedad.APLICADA

    def rechazar(self, motivo: str) -> None:
        if self.estado != EstadoNovedad.PENDIENTE:
            raise NovedadError(f"No se puede rechazar novedad en estado {self.estado}")
        self.estado = EstadoNovedad.RECHAZADA
        self.motivo_rechazo = motivo

    def diferir(self, nuevo_periodo_id: UUID) -> None:
        if self.estado != EstadoNovedad.PENDIENTE:
            raise NovedadError(f"No se puede diferir novedad en estado {self.estado}")
        self.estado = EstadoNovedad.DIFERIDA
        self.periodo_aplicacion_id = nuevo_periodo_id


class NovedadError(Exception):
    pass
