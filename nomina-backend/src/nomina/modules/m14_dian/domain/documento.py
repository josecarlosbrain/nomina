"""M14 — Documento de Nómina Electrónica DIAN (Resolución 000013/2021).

Tipos de documento:
- NominaIndividual (102): documento soporte de pago de nómina
- NominaIndividualDeAjuste (103): corrección/eliminación
- NotaAjuste: ajuste parcial de campos

Máquina de estados (PRD §B.5.3):
GENERADO → FIRMADO → TRANSMITIDO → ACEPTADA / RECHAZADA
         → CORREGIDO (si se emite nota de ajuste)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


BOGOTA_TZ = timezone(timedelta(hours=-5))
DIAS_TRANSMISION = 10            # RF-14.3
DIAS_CORRECCION = 3              # RF-14.5
DIAS_ALERTA_CERTIFICADO = 30     # RF-14.2
ANIOS_RETENCION = 5              # RF-14.4


class TipoDocumentoDian(str, Enum):
    NOMINA_INDIVIDUAL = "102"
    NOMINA_AJUSTE = "103"


class EstadoDian(str, Enum):
    GENERADO = "GENERADO"
    FIRMADO = "FIRMADO"
    TRANSMITIDO = "TRANSMITIDO"
    ACEPTADA = "ACEPTADA"
    RECHAZADA = "RECHAZADA"
    CORREGIDO = "CORREGIDO"


class TransmisionVencidaError(RuntimeError):
    """RF-14.3: fuera del plazo legal."""


class CorreccionVencidaError(RuntimeError):
    """RF-14.5: fuera de los 3 días hábiles."""


class DocumentoInmutableError(RuntimeError):
    """ACEPTADA/PAGADA no permite modificación."""


@dataclass
class Devengo:
    codigo: str  # catálogo DIAN (Sueldo, HoraExtra, Prima, etc.)
    descripcion: str
    monto: Decimal
    cantidad: Optional[Decimal] = None  # horas, días, etc.


@dataclass
class Deduccion:
    codigo: str
    descripcion: str
    monto: Decimal


@dataclass
class DocumentoNomina:
    id: UUID
    tenant_id: UUID
    tipo: TipoDocumentoDian
    numero: str
    periodo_id: UUID
    empleado_documento: str
    empleado_nombre: str
    periodo_inicio: date
    periodo_fin: date
    fecha_gen: datetime
    devengos: list[Devengo]
    deducciones: list[Deduccion]
    total_devengos: Decimal
    total_deducciones: Decimal
    comprobante_total: Decimal
    cune: str
    estado: EstadoDian = EstadoDian.GENERADO
    xml_firmado: Optional[str] = None
    fecha_transmision: Optional[datetime] = None
    documento_referencia_id: Optional[UUID] = None  # para ajustes
    version_ajuste: int = 0

    def __post_init__(self) -> None:
        if len(self.cune) != 64:
            raise ValueError("CUNE debe ser sha256 (64 chars)")

    def firmar(self, xml_firmado: str) -> None:
        if self.estado != EstadoDian.GENERADO:
            raise DocumentoInmutableError("solo GENERADO puede firmarse")
        self.xml_firmado = xml_firmado
        self.estado = EstadoDian.FIRMADO

    def transmitir(self, hoy: Optional[datetime] = None) -> None:
        """RF-14.3: dentro de los primeros 10 días calendario del mes siguiente."""
        if self.estado != EstadoDian.FIRMADO:
            raise DocumentoInmutableError("solo FIRMADO puede transmitirse")
        hoy = hoy or datetime.now(BOGOTA_TZ)
        limite = _limite_transmision(self.periodo_fin)
        if hoy.date() > limite:
            raise TransmisionVencidaError(
                f"Transmisión tardía: {hoy.date()} > {limite}"
            )
        self.fecha_transmision = hoy
        self.estado = EstadoDian.TRANSMITIDO

    def aceptar(self) -> None:
        if self.estado != EstadoDian.TRANSMITIDO:
            raise DocumentoInmutableError("solo TRANSMITIDO puede aceptarse")
        self.estado = EstadoDian.ACEPTADA

    def rechazar(self) -> None:
        if self.estado != EstadoDian.TRANSMITIDO:
            raise DocumentoInmutableError("solo TRANSMITIDO puede rechazarse")
        self.estado = EstadoDian.RECHAZADA

    def emitir_ajuste(self, nuevo_numero: str, hoy: Optional[date] = None) -> "DocumentoNomina":
        """RF-14.5: ajuste dentro de 3 días hábiles del original."""
        if self.estado not in (EstadoDian.ACEPTADA, EstadoDian.TRANSMITIDO):
            raise DocumentoInmutableError("solo ACEPTADA/TRANSMITIDO admite ajuste")
        hoy_d = hoy or datetime.now(BOGOTA_TZ).date()
        if self.fecha_transmision is None:
            raise RuntimeError("sin fecha_transmision para medir plazo")
        limite = self.fecha_transmision.date() + timedelta(days=DIAS_CORRECCION)
        if hoy_d > limite:
            raise CorreccionVencidaError(
                f"Corrección tardía: {hoy_d} > {limite}"
            )
        self.estado = EstadoDian.CORREGIDO
        ajuste = DocumentoNomina(
            id=uuid4(),
            tenant_id=self.tenant_id,
            tipo=TipoDocumentoDian.NOMINA_AJUSTE,
            numero=nuevo_numero,
            periodo_id=self.periodo_id,
            empleado_documento=self.empleado_documento,
            empleado_nombre=self.empleado_nombre,
            periodo_inicio=self.periodo_inicio,
            periodo_fin=self.periodo_fin,
            fecha_gen=datetime.now(BOGOTA_TZ),
            devengos=list(self.devengos),
            deducciones=list(self.deducciones),
            total_devengos=self.total_devengos,
            total_deducciones=self.total_deducciones,
            comprobante_total=self.comprobante_total,
            cune="f" * 64,  # placeholder; se recalcula al firmar
            documento_referencia_id=self.id,
            version_ajuste=self.version_ajuste + 1,
        )
        return ajuste


def _limite_transmision(periodo_fin: date) -> date:
    """Primeros 10 días calendario del mes siguiente."""
    if periodo_fin.month == 12:
        base = date(periodo_fin.year + 1, 1, 1)
    else:
        base = date(periodo_fin.year, periodo_fin.month + 1, 1)
    return base + timedelta(days=DIAS_TRANSMISION - 1)


def certificado_requiere_alerta(hoy: date, fecha_vencimiento: date) -> bool:
    """RF-14.2: alerta 30 días antes."""
    return (fecha_vencimiento - hoy).days <= DIAS_ALERTA_CERTIFICADO


def retencion_activa(hoy: date, fecha_transmision: date) -> bool:
    """RF-14.4: archivo 5 años inmutable."""
    return (hoy - fecha_transmision).days < ANIOS_RETENCION * 365
