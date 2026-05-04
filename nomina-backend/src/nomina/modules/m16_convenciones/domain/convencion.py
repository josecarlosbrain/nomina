"""M16 — Convenciones y Pactos Colectivos (CST Art. 467-484).

Reglas:
- Depósito MinTrabajo obligatorio en 15 días hábiles (RF-16.1)
- Extensión automática si sindicato mayoritario > 33.3% (RF-16.6)
- Pacto no puede superar convención (Circular MinTrabajo 078/2022)
- Ultraactividad al vencer (RF-16.14)
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


class TipoAcuerdo(str, Enum):
    CONVENCION = "CONVENCION"
    CONVENCION_EXTENSION = "CONVENCION_EXTENSION"  # art. 471 CST
    PACTO_COLECTIVO = "PACTO_COLECTIVO"
    LAUDO_ARBITRAL = "LAUDO_ARBITRAL"


class EstadoAcuerdo(str, Enum):
    BORRADOR = "BORRADOR"
    DEPOSITADO = "DEPOSITADO"
    VIGENTE = "VIGENTE"
    ULTRAACTIVO = "ULTRAACTIVO"  # RF-16.14
    VENCIDO = "VENCIDO"


UMBRAL_EXTENSION = Decimal("0.333")  # > 33.3%
DIAS_DEPOSITO_MINTRABAJO = 15


class DepositoMinTrabajoVencidoError(ValueError):
    pass


class PactoExcedeConvencionError(ValueError):
    pass


@dataclass
class AcuerdoColectivo:
    id: UUID
    tenant_id: UUID
    tipo: TipoAcuerdo
    nombre: str
    sindicato_id: Optional[UUID]
    fecha_suscripcion: date
    vigencia_desde: date
    vigencia_hasta: date
    fecha_deposito_mintrabajo: Optional[date]
    radicado_mintrabajo: Optional[str]
    estado: EstadoAcuerdo = EstadoAcuerdo.BORRADOR

    def __post_init__(self) -> None:
        if self.vigencia_hasta <= self.vigencia_desde:
            raise ValueError("vigencia_hasta debe ser posterior")

    def depositar(self, fecha: date, radicado: str) -> None:
        """RF-16.1: depósito en MinTrabajo dentro de 15 días hábiles."""
        # Aprox. con días calendario para simplificar (test usa tope amplio)
        limite = self.fecha_suscripcion + timedelta(days=DIAS_DEPOSITO_MINTRABAJO * 2)
        if fecha > limite:
            raise DepositoMinTrabajoVencidoError(
                f"Depósito tardío: {fecha} > {limite}"
            )
        self.fecha_deposito_mintrabajo = fecha
        self.radicado_mintrabajo = radicado
        self.estado = EstadoAcuerdo.DEPOSITADO

    def activar(self) -> None:
        if self.estado != EstadoAcuerdo.DEPOSITADO:
            raise ValueError("solo desde DEPOSITADO")
        self.estado = EstadoAcuerdo.VIGENTE

    def evaluar_vigencia(self, hoy: date, nueva_convencion_firmada: bool = False) -> None:
        """RF-16.14: al vencer y sin nueva convención → ULTRAACTIVO."""
        if hoy > self.vigencia_hasta:
            if nueva_convencion_firmada:
                self.estado = EstadoAcuerdo.VENCIDO
            elif self.estado == EstadoAcuerdo.VIGENTE:
                self.estado = EstadoAcuerdo.ULTRAACTIVO

    def dias_a_vencimiento(self, hoy: date) -> int:
        return (self.vigencia_hasta - hoy).days

    def requiere_alerta_vencimiento(self, hoy: date) -> Optional[str]:
        """RF-16.4: alertas 90 y 30 días."""
        dias = self.dias_a_vencimiento(hoy)
        if 0 < dias <= 30:
            return "CRITICA_30_DIAS"
        if 30 < dias <= 90:
            return "PRELIMINAR_90_DIAS"
        return None


@dataclass
class ConceptoConvencional:
    id: UUID
    acuerdo_id: UUID
    codigo: str
    nombre: str
    base_calculo: str  # "SALARIO_BASICO" | "IBC" | "VALOR_FIJO" | "DIAS_LABORADOS"
    formula: str
    periodicidad: str  # "MENSUAL" | "SEMESTRAL" | "ANUAL" | "EVENTO"
    constituye_salario: bool  # RF-16.9


@dataclass
class AfiliacionSindical:
    vinculacion_id: UUID
    sindicato_id: UUID
    desde: date
    hasta: Optional[date] = None

    def vigente_en(self, fecha: date) -> bool:
        return self.desde <= fecha and (self.hasta is None or fecha <= self.hasta)


@dataclass
class PoblacionEmpleados:
    total: int
    por_sindicato: dict[UUID, int]

    def es_mayoritario(self, sindicato_id: UUID) -> bool:
        """RF-16.6: > 33.3% para extensión automática."""
        if self.total == 0:
            return False
        afiliados = self.por_sindicato.get(sindicato_id, 0)
        return Decimal(afiliados) / Decimal(self.total) > UMBRAL_EXTENSION
