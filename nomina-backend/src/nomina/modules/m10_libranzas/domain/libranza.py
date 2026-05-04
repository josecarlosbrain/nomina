"""M10 — Libranzas (Ley 1527/2012, Decreto 1069/2015).

Reglas principales (PRD §4.9):
- Tope legal: neto ≥ 50% del salario tras deducciones de ley + nueva cuota (RF-10.1)
- Autorización escrita e irrevocable obligatoria (campo RF 4.9.1)
- Código RUNEOL obligatorio
- No se descuenta sobre prestaciones sociales al retiro (RF-10.5)
- No se descuenta sobre auxilio de incapacidad (RF-10.4)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class TipoCuota(str, Enum):
    FIJA = "FIJA"
    VARIABLE = "VARIABLE"  # indexada (UVC, IPC)


class Periodicidad(str, Enum):
    MENSUAL = "MENSUAL"
    QUINCENAL_PRIMERA = "QUINCENAL_PRIMERA"
    QUINCENAL_SEGUNDA = "QUINCENAL_SEGUNDA"


class EstadoLibranza(str, Enum):
    REGISTRADA = "REGISTRADA"
    ACTIVA = "ACTIVA"
    SUSPENDIDA = "SUSPENDIDA"      # RF-10.3 cupo insuficiente
    CANCELADA = "CANCELADA"
    CUMPLIDA = "CUMPLIDA"
    RECHAZADA = "RECHAZADA"


class LibranzaInvalidaError(ValueError):
    pass


class TransicionLibranzaInvalidaError(ValueError):
    pass


class CupoInsuficienteError(RuntimeError):
    """RF-10.1: si la nueva cuota deja al empleado con neto < 50%."""


@dataclass
class Libranza:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    numero_operadora: str
    codigo_runeol: str
    operadora_nombre: str
    tipo_cuota: TipoCuota
    valor_cuota: Decimal
    cuotas_totales: int
    cuotas_pagadas: int
    fecha_primera_cuota: date
    periodicidad: Periodicidad
    cuenta_bancaria: str
    autorizacion_hash: str  # sha256 del documento escrito irrevocable
    estado: EstadoLibranza = EstadoLibranza.REGISTRADA
    fecha_registro: date = field(default_factory=date.today)

    _TRANSICIONES = {
        EstadoLibranza.REGISTRADA: {EstadoLibranza.ACTIVA, EstadoLibranza.RECHAZADA},
        EstadoLibranza.ACTIVA: {
            EstadoLibranza.SUSPENDIDA,
            EstadoLibranza.CANCELADA,
            EstadoLibranza.CUMPLIDA,
        },
        EstadoLibranza.SUSPENDIDA: {EstadoLibranza.ACTIVA, EstadoLibranza.CANCELADA},
        EstadoLibranza.CUMPLIDA: set(),
        EstadoLibranza.CANCELADA: set(),
        EstadoLibranza.RECHAZADA: set(),
    }

    def __post_init__(self) -> None:
        if not self.codigo_runeol:
            raise LibranzaInvalidaError("codigo_runeol obligatorio (Ley 1527/2012)")
        if not self.autorizacion_hash or len(self.autorizacion_hash) != 64:
            raise LibranzaInvalidaError(
                "autorizacion_hash sha256 requerido (64 hex)"
            )
        if self.valor_cuota <= Decimal("0"):
            raise LibranzaInvalidaError("valor_cuota debe ser positivo")
        if self.cuotas_totales <= 0:
            raise LibranzaInvalidaError("cuotas_totales debe ser positivo")
        if self.cuotas_pagadas < 0 or self.cuotas_pagadas > self.cuotas_totales:
            raise LibranzaInvalidaError("cuotas_pagadas fuera de rango")

    @classmethod
    def registrar(
        cls,
        tenant_id: UUID,
        vinculacion_id: UUID,
        numero_operadora: str,
        codigo_runeol: str,
        operadora_nombre: str,
        tipo_cuota: TipoCuota,
        valor_cuota: Decimal,
        cuotas_totales: int,
        fecha_primera_cuota: date,
        periodicidad: Periodicidad,
        cuenta_bancaria: str,
        autorizacion_hash: str,
    ) -> "Libranza":
        return cls(
            id=uuid4(),
            tenant_id=tenant_id,
            vinculacion_id=vinculacion_id,
            numero_operadora=numero_operadora,
            codigo_runeol=codigo_runeol,
            operadora_nombre=operadora_nombre,
            tipo_cuota=tipo_cuota,
            valor_cuota=valor_cuota,
            cuotas_totales=cuotas_totales,
            cuotas_pagadas=0,
            fecha_primera_cuota=fecha_primera_cuota,
            periodicidad=periodicidad,
            cuenta_bancaria=cuenta_bancaria,
            autorizacion_hash=autorizacion_hash,
        )

    def activar(self) -> None:
        self._t(EstadoLibranza.ACTIVA)

    def suspender(self) -> None:
        self._t(EstadoLibranza.SUSPENDIDA)

    def reactivar(self) -> None:
        if self.estado != EstadoLibranza.SUSPENDIDA:
            raise TransicionLibranzaInvalidaError("solo desde SUSPENDIDA")
        self._t(EstadoLibranza.ACTIVA)

    def cancelar(self) -> None:
        self._t(EstadoLibranza.CANCELADA)

    def rechazar(self) -> None:
        self._t(EstadoLibranza.RECHAZADA)

    def registrar_cuota_pagada(self) -> None:
        if self.estado != EstadoLibranza.ACTIVA:
            raise TransicionLibranzaInvalidaError("solo ACTIVA")
        self.cuotas_pagadas += 1
        if self.cuotas_pagadas >= self.cuotas_totales:
            self._t(EstadoLibranza.CUMPLIDA)

    def cuotas_pendientes(self) -> int:
        return max(0, self.cuotas_totales - self.cuotas_pagadas)

    def saldo_pendiente(self) -> Decimal:
        return Decimal(self.cuotas_pendientes()) * self.valor_cuota

    def _t(self, nuevo: EstadoLibranza) -> None:
        if nuevo not in self._TRANSICIONES[self.estado]:
            raise TransicionLibranzaInvalidaError(
                f"{self.estado.value} → {nuevo.value} no permitido"
            )
        self.estado = nuevo
