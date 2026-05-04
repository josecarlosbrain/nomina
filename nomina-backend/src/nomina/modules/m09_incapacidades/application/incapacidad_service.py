"""M09 — IncapacidadService: liquidación por tramos.

Tabla de tramos por tipo:
- EG:  1-2 EMPLEADOR 100% | 3-90 EPS 66.67% | 91-180 EPS 50% | 181-540 FONDO 50%
- AT/EL: 1..∞ ARL 100%
- MAT/PAT: EPS 100% todo el rango
LEGAL-01: IBC ≥ 1×SMLMV (piso aplicado al calcular el valor por día).
LEGAL-03: auxilio transporte NO forma parte del IBC de incapacidad (responsabilidad del caller).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal
from typing import Optional

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ...m04_historia.domain.historia import SegmentoHistoria, TipoSegmento
from ..domain.incapacidad import Incapacidad, OrigenPago, TipoIncapacidad

PISO_IBC_SMLMV = 1
DOS_TERCIOS = Decimal("2") / Decimal("3")
MEDIO = Decimal("0.5")
UNO = Decimal("1.0")


@dataclass
class TarifaDia:
    desde: int  # día relativo (1-based)
    hasta: int  # inclusive
    tarifa: Decimal
    origen: OrigenPago


@dataclass
class TramoLiquidacion:
    desde: int
    hasta: int
    dias: int
    tarifa: Decimal
    origen: OrigenPago
    valor: Decimal


@dataclass
class LiquidacionIncapacidad:
    incapacidad_id: object
    tramos: list[TramoLiquidacion] = field(default_factory=list)

    def total(self) -> Decimal:
        return sum((t.valor for t in self.tramos), Decimal("0"))


_TABLA_EG = [
    TarifaDia(1, 2, UNO, OrigenPago.EMPLEADOR),
    TarifaDia(3, 90, DOS_TERCIOS, OrigenPago.EPS),
    TarifaDia(91, 180, MEDIO, OrigenPago.EPS),
    TarifaDia(181, 540, MEDIO, OrigenPago.FONDO_PENSION),
]
_TABLA_AT = [TarifaDia(1, 99999, UNO, OrigenPago.ARL)]
_TABLA_MAT = [TarifaDia(1, 99999, UNO, OrigenPago.EPS)]
_TABLA_PAT = [TarifaDia(1, 99999, UNO, OrigenPago.EPS)]


def _tabla(tipo: TipoIncapacidad) -> list[TarifaDia]:
    if tipo == TipoIncapacidad.ENFERMEDAD_GENERAL:
        return _TABLA_EG
    if tipo in (TipoIncapacidad.ACCIDENTE_TRABAJO, TipoIncapacidad.ENFERMEDAD_LABORAL):
        return _TABLA_AT
    if tipo == TipoIncapacidad.LICENCIA_MATERNIDAD:
        return _TABLA_MAT
    return _TABLA_PAT


class IncapacidadService:
    def __init__(self, tarifas_db: list[TarifaDia] | None = None):
        """tarifas_db: tarifas cargadas desde tabla tarifa_incapacidad (si existen)."""
        self._tarifas_db = tarifas_db

    def _get_tabla(self, tipo: TipoIncapacidad) -> list[TarifaDia]:
        """Usa tarifas de DB si existen, sino fallback a las hardcodeadas."""
        if self._tarifas_db:
            tipo_str = tipo.value
            filtradas = [t for t in self._tarifas_db if getattr(t, '_tipo_str', '') == tipo_str]
            if filtradas:
                return filtradas
        return _tabla(tipo)

    def liquidar(self, inc: Incapacidad, smlmv: Decimal) -> LiquidacionIncapacidad:
        smlmv_d = to_decimal(smlmv)
        ibc_eff = max(Decimal(inc.ibc), smlmv_d * PISO_IBC_SMLMV)
        total_dias = inc.dias()
        base_dia = ibc_eff / Decimal("30")

        liq = LiquidacionIncapacidad(incapacidad_id=inc.id)
        for franja in self._get_tabla(inc.tipo):
            if franja.desde > total_dias:
                break
            desde = franja.desde
            hasta = min(franja.hasta, total_dias)
            dias_tramo = hasta - desde + 1
            if dias_tramo <= 0:
                continue
            valor = round_ceiling_peso(base_dia * Decimal(dias_tramo) * franja.tarifa)
            liq.tramos.append(
                TramoLiquidacion(
                    desde=desde,
                    hasta=hasta,
                    dias=dias_tramo,
                    tarifa=franja.tarifa,
                    origen=franja.origen,
                    valor=valor,
                )
            )
        return liq

    def a_segmento_historia(
        self, inc: Incapacidad, tenant_id=None
    ) -> SegmentoHistoria:
        from uuid import uuid4
        return SegmentoHistoria(
            id=uuid4(),
            tenant_id=tenant_id or uuid4(),
            vinculacion_id=inc.vinculacion_id,
            tipo=TipoSegmento.INCAPACIDAD,
            fecha_inicio=inc.fecha_inicio,
            fecha_fin=inc.fecha_fin,
        )
