"""M26 — Dispersión de Pagos Bancarios."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class EstadoDispersion(str, Enum):
    GENERADO = "GENERADO"
    ENVIADO_BANCO = "ENVIADO_BANCO"
    CONFIRMADO = "CONFIRMADO"
    RECHAZADO_PARCIAL = "RECHAZADO_PARCIAL"


class FormatoBanco(str, Enum):
    BANCOLOMBIA_PAB = "BANCOLOMBIA_PAB"
    BANCOLOMBIA_SAP = "BANCOLOMBIA_SAP"
    BOGOTA_TXT = "BOGOTA_TXT"
    DAVIVIENDA_CSV = "DAVIVIENDA_CSV"
    BBVA_PGP = "BBVA_PGP"
    AGRARIO_TXT = "AGRARIO_TXT"
    ACH_GENERICO = "ACH_GENERICO"
    PAIN001_ISO20022 = "PAIN001_ISO20022"


class TipoCuenta(str, Enum):
    AHORROS = "AHORROS"
    CORRIENTE = "CORRIENTE"


class DispersionInvalidaError(ValueError):
    pass


@dataclass
class LineaDispersion:
    empleado_documento: str
    empleado_nombre: str
    tipo_cuenta: TipoCuenta
    numero_cuenta: str
    banco_destino_codigo: str  # Código Banco de la República
    valor: Decimal
    referencia: str  # número nómina período

    def __post_init__(self) -> None:
        if self.valor <= Decimal("0"):
            raise DispersionInvalidaError(
                f"RF-26.2: valor debe ser > 0 ({self.empleado_documento})"
            )
        if not self.numero_cuenta:
            raise DispersionInvalidaError("RF-26.3: cuenta bancaria obligatoria")


@dataclass
class ArchivoDispersion:
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    formato: FormatoBanco
    banco_pagador_codigo: str
    lineas: list[LineaDispersion]
    fecha_pago: date
    estado: EstadoDispersion = EstadoDispersion.GENERADO
    total: Decimal = field(default=Decimal("0"))
    rechazos: list[dict] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.total = sum((l.valor for l in self.lineas), start=Decimal("0"))

    def marcar_enviado(self) -> None:
        if self.estado != EstadoDispersion.GENERADO:
            raise DispersionInvalidaError("solo GENERADO puede enviarse")
        self.estado = EstadoDispersion.ENVIADO_BANCO

    def confirmar(self) -> None:
        if self.estado != EstadoDispersion.ENVIADO_BANCO:
            raise DispersionInvalidaError("solo ENVIADO puede confirmarse")
        self.estado = EstadoDispersion.CONFIRMADO

    def registrar_rechazo(self, empleado_doc: str, motivo: str) -> None:
        self.rechazos.append({"empleado": empleado_doc, "motivo": motivo})
        self.estado = EstadoDispersion.RECHAZADO_PARCIAL
