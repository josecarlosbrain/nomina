"""M29 — Servicio de cálculo de retención en la fuente laboral.

Procedimiento 1 (Art. 383 ET): tabla de rangos en UVT sobre ingreso gravable mensual.
Tabla y límites se cargan desde DB (parametrizables).
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal


# Fallback solo si no hay tabla en DB
_TABLA_RETENCION_P1_DEFAULT = [
    (Decimal("0"), Decimal("95"), Decimal("0"), Decimal("0")),
    (Decimal("95"), Decimal("150"), Decimal("0.19"), Decimal("0")),
    (Decimal("150"), Decimal("360"), Decimal("0.28"), Decimal("10.45")),
    (Decimal("360"), Decimal("640"), Decimal("0.33"), Decimal("69.25")),
    (Decimal("640"), Decimal("945"), Decimal("0.35"), Decimal("161.65")),
    (Decimal("945"), Decimal("2300"), Decimal("0.37"), Decimal("268.40")),
    (Decimal("2300"), Decimal("999999"), Decimal("0.39"), Decimal("770.75")),
]


@dataclass
class ResultadoRetencion:
    ingreso_bruto: Decimal
    ingreso_no_constitutivo: Decimal
    deducciones_art387: Decimal
    renta_exenta_25: Decimal
    base_gravable: Decimal
    base_gravable_uvt: Decimal
    retencion: Decimal
    uvt_valor: Decimal


@dataclass
class LimitesDeduccion:
    """Límites parametrizables para deducciones tributarias."""
    tope_general_pct: Decimal = Decimal("0.40")
    renta_exenta_pct: Decimal = Decimal("0.25")


class RetencionService:
    """Cálculo de retención en la fuente - Procedimiento 1."""

    def __init__(
        self,
        tabla_rangos: list[tuple[Decimal, Decimal, Decimal, Decimal]] | None = None,
        limites: LimitesDeduccion | None = None,
    ):
        self._tabla = tabla_rangos or _TABLA_RETENCION_P1_DEFAULT
        self._limites = limites or LimitesDeduccion()

    def calcular(
        self,
        ingreso_bruto: Decimal,
        aporte_salud_empleado: Decimal,
        aporte_pension_empleado: Decimal,
        fondo_solidaridad: Decimal,
        deducciones_art387: Decimal,
        uvt_valor: Decimal,
    ) -> ResultadoRetencion:
        ib = to_decimal(ingreso_bruto)
        uvt = to_decimal(uvt_valor)

        if ib <= Decimal("0") or uvt <= Decimal("0"):
            return ResultadoRetencion(
                ingreso_bruto=ib, ingreso_no_constitutivo=Decimal("0"),
                deducciones_art387=Decimal("0"), renta_exenta_25=Decimal("0"),
                base_gravable=Decimal("0"), base_gravable_uvt=Decimal("0"),
                retencion=Decimal("0"), uvt_valor=uvt,
            )

        # 1. Ingreso no constitutivo de renta
        incr = aporte_salud_empleado + aporte_pension_empleado + fondo_solidaridad

        # 2. Subtotal 1
        subtotal1 = max(Decimal("0"), ib - incr)

        # 3. Deducciones Art. 387 con tope parametrizable
        tope_pct = self._limites.tope_general_pct
        tope_ded = ib * tope_pct
        ded_387 = min(to_decimal(deducciones_art387), tope_ded)

        # 4. Subtotal 2
        subtotal2 = max(Decimal("0"), subtotal1 - ded_387)

        # 5. Renta exenta (parametrizable)
        renta_exenta_pct = self._limites.renta_exenta_pct
        renta_exenta = subtotal2 * renta_exenta_pct
        total_beneficios = ded_387 + renta_exenta
        if total_beneficios > tope_ded:
            renta_exenta = max(Decimal("0"), tope_ded - ded_387)

        # 6. Base gravable
        base_gravable = max(Decimal("0"), subtotal2 - renta_exenta)

        # 7. Convertir a UVT
        base_uvt = base_gravable / uvt

        # 8. Aplicar tabla (parametrizable)
        retencion_uvt = Decimal("0")
        for desde, hasta, tarifa, acum in self._tabla:
            if base_uvt > desde:
                if base_uvt <= hasta:
                    retencion_uvt = (base_uvt - desde) * tarifa + acum
                    break

        retencion = round_ceiling_peso(retencion_uvt * uvt)

        return ResultadoRetencion(
            ingreso_bruto=ib,
            ingreso_no_constitutivo=incr,
            deducciones_art387=ded_387,
            renta_exenta_25=renta_exenta,
            base_gravable=base_gravable,
            base_gravable_uvt=base_uvt,
            retencion=retencion,
            uvt_valor=uvt,
        )
