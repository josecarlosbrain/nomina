"""M25 — Migración de Nóminas Históricas.

Carga masiva desde CSV/Excel del histórico de períodos liquidados en sistemas
legados (Pisami, HAS, SAP, etc.) con validación estricta de integridad y
cuadratura total devengado-deducido.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


class EstadoMigracion(str, Enum):
    CARGADA = "CARGADA"
    VALIDADA = "VALIDADA"
    RECHAZADA = "RECHAZADA"
    APLICADA = "APLICADA"


class MigracionError(ValueError):
    pass


@dataclass
class FilaNominaHistorica:
    periodo: str  # YYYY-MM
    empleado_documento: str
    empleado_nombre: str
    total_devengado: Decimal
    total_deducido: Decimal
    neto: Decimal
    concepto_json: str  # detalle de conceptos (raw)

    def cuadra(self) -> bool:
        return self.neto == (self.total_devengado - self.total_deducido)


@dataclass
class ErrorFila:
    fila_num: int
    codigo: str
    mensaje: str
    datos: dict


@dataclass
class LoteMigracion:
    id: UUID
    tenant_id: UUID
    archivo_nombre: str
    archivo_hash: str  # sha256 del CSV original
    fecha_carga: date
    filas: list[FilaNominaHistorica] = field(default_factory=list)
    errores: list[ErrorFila] = field(default_factory=list)
    estado: EstadoMigracion = EstadoMigracion.CARGADA

    def __post_init__(self) -> None:
        if len(self.archivo_hash) != 64:
            raise MigracionError("hash archivo debe ser SHA-256")

    def total_devengado(self) -> Decimal:
        return sum((f.total_devengado for f in self.filas), start=Decimal("0"))

    def total_deducido(self) -> Decimal:
        return sum((f.total_deducido for f in self.filas), start=Decimal("0"))

    def total_neto(self) -> Decimal:
        return sum((f.neto for f in self.filas), start=Decimal("0"))
