"""M29 — Portal de Deducciones Tributarias voluntarias del empleado.

Base legal: Art. 387 ET (dependientes, intereses vivienda, salud prepagada),
Art. 126-1 ET (aportes voluntarios pensión), Art. 126-4 ET (AFC),
Decreto 2250/2017, Ley 1819/2016. Tope general 40% / 1340 UVT/año (art. 336).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


# Defaults legales — se sobreescriben desde parametro_normativo si existen en DB
UVT_TOPE_ANUAL = Decimal("1340")  # art. 336 ET
TOPE_PCT_INGRESO = Decimal("0.40")  # 40%
TOPE_DEPENDIENTES_PCT = Decimal("0.10")  # 10% ingreso bruto
TOPE_DEPENDIENTES_UVT_MES = Decimal("32")  # 32 UVT/mes
TOPE_SALUD_PREPAGADA_UVT_MES = Decimal("16")  # art. 387
TOPE_INTERES_VIVIENDA_UVT_ANO = Decimal("1200")  # art. 119


class TipoDeduccion(str, Enum):
    DEPENDIENTES = "DEPENDIENTES"
    INTERES_VIVIENDA = "INTERES_VIVIENDA"
    SALUD_PREPAGADA = "SALUD_PREPAGADA"
    AFC = "AFC"
    PENSION_VOLUNTARIA = "PENSION_VOLUNTARIA"


class EstadoSolicitud(str, Enum):
    BORRADOR = "BORRADOR"
    RADICADA = "RADICADA"
    APROBADA = "APROBADA"
    RECHAZADA = "RECHAZADA"
    VIGENTE = "VIGENTE"


class DeduccionInvalidaError(ValueError):
    pass


@dataclass
class SoporteDocumental:
    tipo: str
    nombre_archivo: str
    hash_sha256: str
    fecha_carga: date

    def __post_init__(self) -> None:
        if len(self.hash_sha256) != 64:
            raise DeduccionInvalidaError("hash SHA-256 inválido")


@dataclass
class SolicitudDeduccion:
    id: UUID
    tenant_id: UUID
    empleado_documento: str
    anio_gravable: int
    tipo: TipoDeduccion
    valor_mensual: Decimal
    soportes: list[SoporteDocumental]
    estado: EstadoSolicitud = EstadoSolicitud.BORRADOR
    fecha_radicacion: date | None = None
    motivo_rechazo: str | None = None

    def __post_init__(self) -> None:
        if self.valor_mensual <= 0:
            raise DeduccionInvalidaError("valor mensual debe ser > 0")
        if not self.soportes:
            raise DeduccionInvalidaError("al menos un soporte requerido")

    def radicar(self, hoy: date) -> None:
        if self.estado != EstadoSolicitud.BORRADOR:
            raise DeduccionInvalidaError("solo BORRADOR puede radicarse")
        self.estado = EstadoSolicitud.RADICADA
        self.fecha_radicacion = hoy

    def aprobar(self) -> None:
        if self.estado != EstadoSolicitud.RADICADA:
            raise DeduccionInvalidaError("solo RADICADA puede aprobarse")
        self.estado = EstadoSolicitud.APROBADA

    def rechazar(self, motivo: str) -> None:
        if self.estado != EstadoSolicitud.RADICADA:
            raise DeduccionInvalidaError("solo RADICADA puede rechazarse")
        self.estado = EstadoSolicitud.RECHAZADA
        self.motivo_rechazo = motivo

    def marcar_vigente(self) -> None:
        if self.estado != EstadoSolicitud.APROBADA:
            raise DeduccionInvalidaError("solo APROBADA puede quedar vigente")
        self.estado = EstadoSolicitud.VIGENTE
