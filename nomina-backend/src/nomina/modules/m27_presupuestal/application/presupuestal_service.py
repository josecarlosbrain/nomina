"""M27 — Servicio CDP/RP: integración con liquidación de nómina."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID, uuid4

from ..domain.presupuestal import (
    CDP,
    RP,
    EstadoCDP,
    EstadoRP,
    PresupuestalError,
    RubroPresupuestal,
    SaldoInsuficienteError,
)


@dataclass
class SolicitudCDPNomina:
    tenant_id: UUID
    vigencia: int
    rubro_codigo: str
    valor_estimado: Decimal
    periodo_nomina: str
    fecha: date


@dataclass
class EjecucionRubro:
    apropiacion_vigente: Decimal
    comprometido: Decimal
    obligado: Decimal
    pagado: Decimal
    disponible: Decimal
    pct_ejecucion: Decimal


class PresupuestalService:
    def __init__(self) -> None:
        self._rubros: dict[str, RubroPresupuestal] = {}
        self._cdps: dict[UUID, CDP] = {}
        self._rps: dict[UUID, RP] = {}
        self._consec_cdp = 0
        self._consec_rp = 0

    # --- registro maestro ---

    def registrar_rubro(self, rubro: RubroPresupuestal) -> None:
        self._rubros[rubro.codigo] = rubro

    def get_rubro(self, codigo: str) -> RubroPresupuestal:
        if codigo not in self._rubros:
            raise PresupuestalError(f"rubro {codigo} no existe")
        return self._rubros[codigo]

    # --- CDP ---

    def expedir_cdp(self, sol: SolicitudCDPNomina, objeto: str) -> CDP:
        rubro = self.get_rubro(sol.rubro_codigo)
        if sol.valor_estimado > rubro.disponible:
            raise SaldoInsuficienteError(
                f"rubro {rubro.codigo}: disponible {rubro.disponible} < {sol.valor_estimado}"
            )
        self._consec_cdp += 1
        cdp = CDP(
            id=uuid4(),
            tenant_id=sol.tenant_id,
            numero=f"CDP-{sol.vigencia}-{self._consec_cdp:05d}",
            vigencia=sol.vigencia,
            rubro_codigo=sol.rubro_codigo,
            valor=sol.valor_estimado,
            fecha=sol.fecha,
            objeto=objeto,
        )
        self._cdps[cdp.id] = cdp
        return cdp

    # --- RP ---

    def expedir_rp(
        self,
        cdp_id: UUID,
        tercero: str,
        valor: Decimal,
        fecha: date,
        objeto: str,
    ) -> RP:
        cdp = self._cdps.get(cdp_id)
        if cdp is None:
            raise PresupuestalError("CDP no existe")
        cdp.comprometer(valor)
        rubro = self.get_rubro(cdp.rubro_codigo)
        rubro.comprometer(valor)
        self._consec_rp += 1
        rp = RP(
            id=uuid4(),
            tenant_id=cdp.tenant_id,
            numero=f"RP-{cdp.vigencia}-{self._consec_rp:05d}",
            cdp_id=cdp.id,
            tercero=tercero,
            valor=valor,
            fecha=fecha,
            objeto=objeto,
        )
        self._rps[rp.id] = rp
        return rp

    def obligar_rp(self, rp_id: UUID, valor: Decimal) -> None:
        rp = self._rps[rp_id]
        rp.obligar(valor)
        cdp = self._cdps[rp.cdp_id]
        self.get_rubro(cdp.rubro_codigo).obligar(valor)

    def pagar_rp(self, rp_id: UUID, valor: Decimal) -> None:
        rp = self._rps[rp_id]
        rp.pagar(valor)
        cdp = self._cdps[rp.cdp_id]
        self.get_rubro(cdp.rubro_codigo).pagar(valor)

    # --- consultas ---

    def ejecucion_rubro(self, codigo: str) -> EjecucionRubro:
        r = self.get_rubro(codigo)
        pct = (r.comprometido / r.apropiacion_vigente * Decimal("100")) if r.apropiacion_vigente > 0 else Decimal("0")
        return EjecucionRubro(
            apropiacion_vigente=r.apropiacion_vigente,
            comprometido=r.comprometido,
            obligado=r.obligado,
            pagado=r.pagado,
            disponible=r.disponible,
            pct_ejecucion=pct,
        )

    def verificar_disponibilidad_liquidacion(
        self, rubro_codigo: str, valor_liquidacion: Decimal
    ) -> bool:
        return self.get_rubro(rubro_codigo).disponible >= valor_liquidacion
