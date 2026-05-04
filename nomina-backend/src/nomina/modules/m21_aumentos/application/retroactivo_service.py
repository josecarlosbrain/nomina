"""M21 — Cálculo de retroactivos salariales y planillas N de corrección PILA.

RF-21.1: retroactivo mensual = (nuevo - anterior)/30 × días laborados
RF-21.2: reliquidación cesantías + giro fondo en 2 meses
RF-21.3: planilla N por cada período retroactivo
RF-21.4: retirados con retroactivo pendiente
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal


@dataclass
class PeriodoRetro:
    anio: int
    mes: int
    dias_laborados: int
    salario_anterior: Decimal
    salario_nuevo: Decimal
    diferencia: Decimal  # monto del retroactivo del mes


@dataclass
class ResultadoRetroactivo:
    vinculacion_id: object
    fecha_vigencia: date
    fecha_decreto: date
    periodos: list[PeriodoRetro]
    total_retroactivo: Decimal
    impacto_cesantias: Decimal
    planillas_n: list[dict]  # una por período


class RetroactivoService:
    def calcular(
        self,
        vinculacion_id: object,
        salario_anterior: Decimal | int,
        salario_nuevo: Decimal | int,
        fecha_vigencia: date,
        fecha_decreto: date,
        fecha_hasta: date,
        dias_por_mes: int = 30,
    ) -> ResultadoRetroactivo:
        ant = to_decimal(salario_anterior)
        nue = to_decimal(salario_nuevo)
        if nue <= ant:
            raise ValueError("salario_nuevo debe ser mayor que salario_anterior")

        periodos: list[PeriodoRetro] = []
        y, m = fecha_vigencia.year, fecha_vigencia.month
        fin_y, fin_m = fecha_hasta.year, fecha_hasta.month

        while (y, m) <= (fin_y, fin_m):
            dias = dias_por_mes
            # Primer mes: contar desde fecha_vigencia.day
            if (y, m) == (fecha_vigencia.year, fecha_vigencia.month):
                dias = dias_por_mes - fecha_vigencia.day + 1
            diff = round_ceiling_peso(((nue - ant) / Decimal(dias_por_mes)) * Decimal(dias))
            periodos.append(
                PeriodoRetro(
                    anio=y,
                    mes=m,
                    dias_laborados=dias,
                    salario_anterior=ant,
                    salario_nuevo=nue,
                    diferencia=diff,
                )
            )
            m += 1
            if m > 12:
                m = 1
                y += 1

        total = sum((p.diferencia for p in periodos), start=Decimal("0"))
        # Impacto cesantías ≈ (total / 12) aproximación lineal — RF-21.2
        cesantias_extra = round_ceiling_peso(total / Decimal("12"))

        planillas = [
            {
                "tipo": "N",
                "periodo": f"{p.anio:04d}-{p.mes:02d}",
                "ibc_adicional": p.diferencia,
                "motivo": "RETROACTIVO_SALARIAL",
                "fecha_limite_giro": fecha_decreto,
            }
            for p in periodos
        ]

        return ResultadoRetroactivo(
            vinculacion_id=vinculacion_id,
            fecha_vigencia=fecha_vigencia,
            fecha_decreto=fecha_decreto,
            periodos=periodos,
            total_retroactivo=total,
            impacto_cesantias=cesantias_extra,
            planillas_n=planillas,
        )
