"""Control de Dotación — domain entities."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID


class TipoArticulo(str, Enum):
    VESTIMENTA = "vestimenta"
    CALZADO = "calzado"
    EPP = "epp"


class EstadoOrden(str, Enum):
    BORRADOR = "borrador"
    APROBADA = "aprobada"
    RECIBIDA = "recibida"
    CERRADA = "cerrada"


class EstadoCumplimiento(str, Enum):
    AL_DIA = "al_dia"           # 3 entregas realizadas
    PROXIMA = "proxima"         # próxima entrega por vencer
    VENCIDA = "vencida"         # entrega no realizada en periodo

# Periodos de entrega legal: abril (1), agosto (2), diciembre (3)
PERIODOS_ENTREGA = {1: "abril", 2: "agosto", 3: "diciembre"}


@dataclass
class Articulo:
    id: UUID
    tenant_id: UUID
    nombre: str
    tipo: TipoArticulo
    tallas_disponibles: list[str]
    activo: bool = True


@dataclass
class TallaEmpleado:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    tipo_prenda: str  # "camisa", "pantalon", "calzado"
    talla: str
    fecha_registro: date


@dataclass
class Proveedor:
    id: UUID
    tenant_id: UUID
    razon_social: str
    nit: str
    contacto_nombre: Optional[str] = None
    contacto_telefono: Optional[str] = None
    contacto_email: Optional[str] = None


@dataclass
class LineaOrdenCompra:
    id: UUID
    orden_id: UUID
    articulo_id: UUID
    talla: str
    cantidad: int
    valor_unitario: Decimal

    @property
    def subtotal(self) -> Decimal:
        return self.valor_unitario * self.cantidad


@dataclass
class OrdenCompra:
    id: UUID
    tenant_id: UUID
    proveedor_id: UUID
    estado: EstadoOrden = EstadoOrden.BORRADOR
    lineas: list[LineaOrdenCompra] = None

    def __post_init__(self):
        if self.lineas is None:
            self.lineas = []

    @property
    def valor_total(self) -> Decimal:
        return sum(l.subtotal for l in self.lineas) if self.lineas else Decimal("0")


@dataclass
class EntregaDotacion:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    articulo_id: UUID
    talla: str
    fecha_entrega: date
    periodo_anual: int  # 1, 2, 3
    anio: int
    constancia_key: Optional[str] = None  # S3 key
    rechazada: bool = False
    motivo_rechazo: Optional[str] = None


@dataclass(frozen=True)
class CumplimientoDotacion:
    vinculacion_id: UUID
    anio: int
    entregas_requeridas: int  # 3
    entregas_realizadas: int
    estado: EstadoCumplimiento
