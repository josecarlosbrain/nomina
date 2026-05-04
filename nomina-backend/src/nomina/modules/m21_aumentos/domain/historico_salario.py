"""M21 — Historial de salarios inmutable y aumentos.

RF-21.5: inmutable una vez cerrado el período.
RF-21.6: consultado por todas las prestaciones.
RF-21.7: alerta si salario < SMLMV vigente.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class TipoAumento(str, Enum):
    DECRETO_ANUAL = "DECRETO_ANUAL"
    CONVENCION = "CONVENCION"
    ACTO_INDIVIDUAL = "ACTO_INDIVIDUAL"
    NIVELACION = "NIVELACION"
    CORRECCION_ERROR = "CORRECCION_ERROR"


class HistorialInmutableError(RuntimeError):
    """RF-21.5: intento de modificación de registro cerrado."""


class SalarioBajoSMLMVError(ValueError):
    pass


@dataclass
class RegistroHistorialSalario:
    id: UUID
    tenant_id: UUID
    vinculacion_id: UUID
    asignacion_basica: Decimal
    vigencia_desde: date
    vigencia_hasta: Optional[date]
    tipo_cambio: TipoAumento
    documento_soporte: str
    usuario_registro_id: UUID
    retroactivo_aplicado: Optional[Decimal] = None
    cerrado: bool = False  # True si el período al que pertenece ya está cerrado

    def cerrar(self) -> None:
        self.cerrado = True

    def modificar_asignacion(self, nueva: Decimal) -> None:
        if self.cerrado:
            raise HistorialInmutableError(
                "Registro cerrado — no puede modificarse sin corrección con doble autorización"
            )
        if nueva <= Decimal("0"):
            raise ValueError("asignación debe ser positiva")
        self.asignacion_basica = nueva

    def vigente_en(self, fecha: date) -> bool:
        return self.vigencia_desde <= fecha and (
            self.vigencia_hasta is None or fecha <= self.vigencia_hasta
        )


@dataclass
class HistorialSalario:
    """Colección ordenada e inmutable de registros por vinculación."""

    vinculacion_id: UUID
    registros: list[RegistroHistorialSalario] = field(default_factory=list)

    def agregar(self, r: RegistroHistorialSalario) -> None:
        self.registros.append(r)
        self.registros.sort(key=lambda x: x.vigencia_desde)

    def salario_en(self, fecha: date) -> Decimal:
        """RF-21.6: devuelve la asignación básica vigente en la fecha."""
        for r in reversed(self.registros):
            if r.vigente_en(fecha):
                return r.asignacion_basica
        raise ValueError(f"Sin registro vigente en {fecha}")

    def verificar_sobre_smlmv(self, smlmv: Decimal, fecha: date) -> None:
        """RF-21.7: alerta si salario vigente < SMLMV."""
        sal = self.salario_en(fecha)
        if sal < smlmv:
            raise SalarioBajoSMLMVError(
                f"Salario {sal} < SMLMV {smlmv} en {fecha}"
            )
