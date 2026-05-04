"""M12 — DefinitivaService.

Fórmulas (convención días 360 CST):
- Cesantías       = salario_base × días_trabajados / 360
- Intereses ces.  = cesantías × 12% × días_trabajados / 360
- Prima servicios = salario_base × días_trabajados / 360
- Vacaciones      = salario_base × días_trabajados / 720  (15 días/año)
- Indem. moratoria (CST art. 65) = (salario/30) × dias_mora_pago
  * Solo si causal in {DESPIDO_INJUSTO, DESPIDO_JUSTO con mora} y dias_mora_pago > 0.

LEGAL-12 (in dubio pro operario):
- salario_base = max(salario_base_ultimo, salario_promedio_anual) para cesantías y prima.
- ROUND_CEILING al peso (siempre a favor del trabajador).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from uuid import UUID

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ..domain.exceptions import LiquidacionDefinitivaInvalidaError
from ..domain.liquidacion_definitiva import CausalRetiro

DIAS_AÑO_360 = Decimal("360")
TARIFA_INTERESES_CESANTIAS = Decimal("0.12")


@dataclass
class ResumenDefinitiva:
    vinculacion_id: UUID
    fecha_ingreso: date
    fecha_retiro: date
    dias_trabajados: int
    salario_base_liquidacion: Decimal
    cesantias: Decimal
    intereses_cesantias: Decimal
    prima_servicios: Decimal
    vacaciones: Decimal
    indemnizacion_moratoria: Decimal
    descuento_dias_adelantados: Decimal
    total: Decimal


def _dias_360(ini: date, fin: date) -> int:
    y1, m1, d1 = ini.year, ini.month, min(ini.day, 30)
    y2, m2, d2 = fin.year, fin.month, min(fin.day, 30)
    return (y2 - y1) * 360 + (m2 - m1) * 30 + (d2 - d1)


class DefinitivaService:
    def calcular(
        self,
        vinculacion_id: UUID,
        fecha_ingreso: date,
        fecha_retiro: date,
        salario_base_ultimo: Decimal,
        salario_promedio_anual: Decimal,
        causal: CausalRetiro,
        dias_mora_pago: int = 0,
        dias_pagados_adelantado: int = 0,
    ) -> ResumenDefinitiva:
        if fecha_retiro < fecha_ingreso:
            raise LiquidacionDefinitivaInvalidaError(
                f"fecha_retiro {fecha_retiro} < fecha_ingreso {fecha_ingreso}"
            )
        sb = to_decimal(salario_base_ultimo)
        sp = to_decimal(salario_promedio_anual)

        # LEGAL-12: in dubio pro operario → el mayor
        base = max(sb, sp)

        dias = _dias_360(fecha_ingreso, fecha_retiro)
        dias_d = Decimal(dias)

        cesantias = round_ceiling_peso((base * dias_d) / DIAS_AÑO_360)
        intereses = round_ceiling_peso(
            (cesantias * TARIFA_INTERESES_CESANTIAS * dias_d) / DIAS_AÑO_360
        )
        prima = round_ceiling_peso((base * dias_d) / DIAS_AÑO_360)
        # Vacaciones: 15 días hábiles/año ≈ salario × dias/720
        vacaciones = round_ceiling_peso((base * dias_d) / (DIAS_AÑO_360 * 2))

        indem = Decimal("0")
        if (
            causal in (CausalRetiro.DESPIDO_INJUSTO, CausalRetiro.DESPIDO_JUSTO)
            and dias_mora_pago > 0
        ):
            indem = round_ceiling_peso((base / Decimal("30")) * Decimal(dias_mora_pago))

        # Descuento por días pagados por adelantado
        descuento_adelanto = Decimal("0")
        if dias_pagados_adelantado > 0:
            descuento_adelanto = round_ceiling_peso(
                (sb / Decimal("30")) * Decimal(dias_pagados_adelantado)
            )

        total = cesantias + intereses + prima + vacaciones + indem - descuento_adelanto

        return ResumenDefinitiva(
            vinculacion_id=vinculacion_id,
            fecha_ingreso=fecha_ingreso,
            fecha_retiro=fecha_retiro,
            dias_trabajados=dias,
            salario_base_liquidacion=base,
            cesantias=cesantias,
            intereses_cesantias=intereses,
            prima_servicios=prima,
            vacaciones=vacaciones,
            indemnizacion_moratoria=indem,
            descuento_dias_adelantados=descuento_adelanto,
            total=total,
        )
