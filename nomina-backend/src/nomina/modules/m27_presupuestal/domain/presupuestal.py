"""M27 — CDP/RP Presupuestal (Decreto 111/1996 Estatuto Orgánico de Presupuesto)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from uuid import UUID, uuid4


class EstadoCDP(str, Enum):
    EXPEDIDO = "EXPEDIDO"
    COMPROMETIDO = "COMPROMETIDO"
    LIBERADO = "LIBERADO"
    ANULADO = "ANULADO"


class EstadoRP(str, Enum):
    EXPEDIDO = "EXPEDIDO"
    OBLIGADO = "OBLIGADO"
    PAGADO = "PAGADO"
    ANULADO = "ANULADO"


class PresupuestalError(ValueError):
    pass


class SaldoInsuficienteError(PresupuestalError):
    pass


@dataclass
class RubroPresupuestal:
    codigo: str  # ej. "2.1.1.01.01 Sueldos personal nómina"
    nombre: str
    apropiacion_inicial: Decimal
    adiciones: Decimal = Decimal("0")
    reducciones: Decimal = Decimal("0")
    comprometido: Decimal = Decimal("0")
    obligado: Decimal = Decimal("0")
    pagado: Decimal = Decimal("0")

    @property
    def apropiacion_vigente(self) -> Decimal:
        return self.apropiacion_inicial + self.adiciones - self.reducciones

    @property
    def disponible(self) -> Decimal:
        return self.apropiacion_vigente - self.comprometido

    def comprometer(self, valor: Decimal) -> None:
        if valor <= 0:
            raise PresupuestalError("valor debe ser > 0")
        if valor > self.disponible:
            raise SaldoInsuficienteError(
                f"rubro {self.codigo}: disponible {self.disponible} < requerido {valor}"
            )
        self.comprometido += valor

    def obligar(self, valor: Decimal) -> None:
        if valor > self.comprometido - self.obligado:
            raise PresupuestalError("no se puede obligar más de lo comprometido")
        self.obligado += valor

    def pagar(self, valor: Decimal) -> None:
        if valor > self.obligado - self.pagado:
            raise PresupuestalError("no se puede pagar más de lo obligado")
        self.pagado += valor


@dataclass
class CDP:
    """Certificado de Disponibilidad Presupuestal."""
    id: UUID
    tenant_id: UUID
    numero: str
    vigencia: int
    rubro_codigo: str
    valor: Decimal
    fecha: date
    objeto: str
    estado: EstadoCDP = EstadoCDP.EXPEDIDO
    saldo_comprometido: Decimal = field(default=Decimal("0"))

    def __post_init__(self) -> None:
        if self.valor <= 0:
            raise PresupuestalError("CDP debe tener valor > 0")

    @property
    def saldo_disponible(self) -> Decimal:
        return self.valor - self.saldo_comprometido

    def comprometer(self, valor: Decimal) -> None:
        if self.estado == EstadoCDP.ANULADO:
            raise PresupuestalError("CDP anulado")
        if valor > self.saldo_disponible:
            raise SaldoInsuficienteError(
                f"CDP {self.numero}: disponible {self.saldo_disponible} < {valor}"
            )
        self.saldo_comprometido += valor
        if self.saldo_comprometido == self.valor:
            self.estado = EstadoCDP.COMPROMETIDO

    def anular(self) -> None:
        if self.saldo_comprometido > 0:
            raise PresupuestalError("no anular CDP con compromisos activos")
        self.estado = EstadoCDP.ANULADO


@dataclass
class RP:
    """Registro Presupuestal (compromiso)."""
    id: UUID
    tenant_id: UUID
    numero: str
    cdp_id: UUID
    tercero: str
    valor: Decimal
    fecha: date
    objeto: str
    estado: EstadoRP = EstadoRP.EXPEDIDO
    obligado: Decimal = field(default=Decimal("0"))
    pagado: Decimal = field(default=Decimal("0"))

    def __post_init__(self) -> None:
        if self.valor <= 0:
            raise PresupuestalError("RP debe tener valor > 0")

    def obligar(self, valor: Decimal) -> None:
        if self.estado not in (EstadoRP.EXPEDIDO, EstadoRP.OBLIGADO):
            raise PresupuestalError(f"RP {self.numero}: estado {self.estado}")
        if self.obligado + valor > self.valor:
            raise PresupuestalError("obligación excede RP")
        self.obligado += valor
        self.estado = EstadoRP.OBLIGADO

    def pagar(self, valor: Decimal) -> None:
        if self.estado != EstadoRP.OBLIGADO:
            raise PresupuestalError("solo OBLIGADO puede pagarse")
        if self.pagado + valor > self.obligado:
            raise PresupuestalError("pago excede obligación")
        self.pagado += valor
        if self.pagado == self.valor:
            self.estado = EstadoRP.PAGADO
