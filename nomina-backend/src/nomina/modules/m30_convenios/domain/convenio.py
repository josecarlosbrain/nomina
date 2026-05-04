"""M30 — Convenios: servicios opcionales con descuento en nómina.

Ejemplos: seguros funerarios, medicina prepagada, gimnasio, seguros de vida.
El empleador ofrece servicios de terceros y descuenta el valor de la nómina.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


class EstadoConvenio(str, Enum):
    ACTIVO = "ACTIVO"
    SUSPENDIDO = "SUSPENDIDO"
    INACTIVO = "INACTIVO"


class EstadoSuscripcion(str, Enum):
    ACTIVA = "ACTIVA"
    SUSPENDIDA = "SUSPENDIDA"
    CANCELADA = "CANCELADA"


class Periodicidad(str, Enum):
    MENSUAL = "MENSUAL"
    QUINCENAL = "QUINCENAL"


@dataclass
class Convenio:
    """Servicio ofrecido a empleados con descuento en nómina."""
    id: UUID
    tenant_id: UUID
    nombre: str
    proveedor: str
    descripcion: str
    valor_cuota: Decimal
    periodicidad: Periodicidad
    estado: EstadoConvenio = EstadoConvenio.ACTIVO
    fecha_creacion: date = field(default_factory=date.today)

    def __post_init__(self) -> None:
        if not self.nombre.strip():
            raise ValueError("nombre es obligatorio")
        if not self.proveedor.strip():
            raise ValueError("proveedor es obligatorio")
        if self.valor_cuota <= Decimal("0"):
            raise ValueError("valor_cuota debe ser positivo")


@dataclass
class Suscripcion:
    """Inscripción de un empleado a un convenio."""
    id: UUID
    tenant_id: UUID
    convenio_id: UUID
    vinculacion_id: UUID
    estado: EstadoSuscripcion = EstadoSuscripcion.ACTIVA
    fecha_inicio: date = field(default_factory=date.today)
    fecha_fin: date | None = None
