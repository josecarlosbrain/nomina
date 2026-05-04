"""M11 — Embargos Judiciales: dominio.

Referencias legales:
- CST Art. 154, 155, 156
- Ley 1098/2006 Art. 134 (alimentos menores)
- Código Civil Art. 411 (alimentos otros)
- Ley 75/1968 (responsabilidad solidaria empleador)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class CategoriaEmbargo(str, Enum):
    """Categorías del PRD §4.10 en orden de prelación (menor = mayor prioridad)."""

    ALIMENTOS_MENORES = "ALIMENTOS_MENORES"   # A — 1° máxima
    ALIMENTOS_OTROS = "ALIMENTOS_OTROS"       # B — 2°
    COOPERATIVAS = "COOPERATIVAS"             # C — 3°
    ORDINARIO = "ORDINARIO"                   # D — 4° mínima

    @property
    def prelacion(self) -> int:
        return {
            CategoriaEmbargo.ALIMENTOS_MENORES: 1,
            CategoriaEmbargo.ALIMENTOS_OTROS: 2,
            CategoriaEmbargo.COOPERATIVAS: 3,
            CategoriaEmbargo.ORDINARIO: 4,
        }[self]

    @property
    def es_alimentos(self) -> bool:
        return self in (
            CategoriaEmbargo.ALIMENTOS_MENORES,
            CategoriaEmbargo.ALIMENTOS_OTROS,
        )


class EstadoEmbargo(str, Enum):
    REGISTRADO = "REGISTRADO"     # Auto judicial registrado, aún no notificado
    ACTIVO = "ACTIVO"             # Notificado al empleador, en descuento
    SUSPENDIDO = "SUSPENDIDO"     # Suspensión judicial temporal
    TERMINADO = "TERMINADO"       # Levantamiento u oficio de cese
    CUMPLIDO = "CUMPLIDO"         # Monto total pagado


class AutoJudicialIncompletoError(ValueError):
    """RF-11.prerrequisito: faltan datos obligatorios del auto judicial."""


class TransicionEmbargoInvalidaError(ValueError):
    pass


@dataclass
class AutoJudicial:
    """Registro del auto judicial. Obligatorio antes de activar embargo."""

    numero_proceso: str
    despacho: str
    fecha_auto: date
    fecha_notificacion: Optional[date]
    oficio_digital_hash: str  # sha256 del PDF almacenado

    def __post_init__(self) -> None:
        if not self.numero_proceso or not self.numero_proceso.strip():
            raise AutoJudicialIncompletoError("numero_proceso requerido")
        if not self.despacho or not self.despacho.strip():
            raise AutoJudicialIncompletoError("despacho requerido")
        if not self.oficio_digital_hash or len(self.oficio_digital_hash) != 64:
            raise AutoJudicialIncompletoError(
                "oficio_digital_hash sha256 requerido (64 hex chars)"
            )


@dataclass
class Embargo:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    categoria: CategoriaEmbargo
    monto_total: Decimal  # monto a pagar total (puede ser None para pensión alimentaria recurrente)
    cuota_mensual_fija: Optional[Decimal]  # si None, se calcula sobre tope
    cuenta_judicial: str
    auto: AutoJudicial
    estado: EstadoEmbargo = EstadoEmbargo.REGISTRADO
    monto_pagado: Decimal = field(default_factory=lambda: Decimal("0"))
    _TRANSICIONES = {
        EstadoEmbargo.REGISTRADO: {EstadoEmbargo.ACTIVO, EstadoEmbargo.TERMINADO},
        EstadoEmbargo.ACTIVO: {
            EstadoEmbargo.SUSPENDIDO,
            EstadoEmbargo.CUMPLIDO,
            EstadoEmbargo.TERMINADO,
        },
        EstadoEmbargo.SUSPENDIDO: {EstadoEmbargo.ACTIVO, EstadoEmbargo.TERMINADO},
        EstadoEmbargo.CUMPLIDO: set(),
        EstadoEmbargo.TERMINADO: set(),
    }

    def __post_init__(self) -> None:
        if self.monto_total < Decimal("0"):
            raise ValueError("monto_total no puede ser negativo")
        if self.cuota_mensual_fija is not None and self.cuota_mensual_fija <= Decimal("0"):
            raise ValueError("cuota_mensual_fija debe ser positiva")

    def activar(self) -> None:
        """Activa el embargo. Requiere notificación al empleador."""
        if self.auto.fecha_notificacion is None:
            raise TransicionEmbargoInvalidaError(
                "No se puede activar sin fecha_notificacion al empleador"
            )
        self._transicionar(EstadoEmbargo.ACTIVO)

    def suspender(self) -> None:
        self._transicionar(EstadoEmbargo.SUSPENDIDO)

    def reactivar(self) -> None:
        if self.estado != EstadoEmbargo.SUSPENDIDO:
            raise TransicionEmbargoInvalidaError("solo desde SUSPENDIDO")
        self._transicionar(EstadoEmbargo.ACTIVO)

    def terminar(self) -> None:
        self._transicionar(EstadoEmbargo.TERMINADO)

    def registrar_pago(self, monto: Decimal) -> None:
        if self.estado != EstadoEmbargo.ACTIVO:
            raise TransicionEmbargoInvalidaError("solo ACTIVO puede recibir pago")
        if monto <= Decimal("0"):
            raise ValueError("monto debe ser positivo")
        self.monto_pagado += monto
        if self.monto_total > Decimal("0") and self.monto_pagado >= self.monto_total:
            self.monto_pagado = self.monto_total
            self._transicionar(EstadoEmbargo.CUMPLIDO)

    def saldo_pendiente(self) -> Decimal:
        if self.monto_total == Decimal("0"):
            return Decimal("0")  # recurrente (alimentos) — sin monto total
        return max(Decimal("0"), self.monto_total - self.monto_pagado)

    def _transicionar(self, nuevo: EstadoEmbargo) -> None:
        permitidos = self._TRANSICIONES[self.estado]
        if nuevo not in permitidos:
            raise TransicionEmbargoInvalidaError(
                f"{self.estado.value} → {nuevo.value} no permitido"
            )
        self.estado = nuevo

    @classmethod
    def nuevo(
        cls,
        tenant_id: UUID,
        vinculacion_id: UUID,
        categoria: CategoriaEmbargo,
        monto_total: Decimal,
        cuenta_judicial: str,
        auto: AutoJudicial,
        cuota_mensual_fija: Optional[Decimal] = None,
    ) -> "Embargo":
        return cls(
            id=uuid4(),
            tenant_id=tenant_id,
            vinculacion_id=vinculacion_id,
            categoria=categoria,
            monto_total=monto_total,
            cuota_mensual_fija=cuota_mensual_fija,
            cuenta_judicial=cuenta_judicial,
            auto=auto,
        )
