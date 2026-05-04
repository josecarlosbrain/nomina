"""M24 — ProvisionService: calculo mensual de provisiones de nomina.

Causaciones mensuales:
- Cesantias: 8.33% del salario (1/12)
- Intereses cesantias: 1% mensual sobre cesantias acumuladas
- Prima servicios: 8.33% del salario (1/12)
- Vacaciones: 4.17% del salario (15/360)

Legal: CST Art. 249, 306, 186; Ley 52/1975.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Iterable
from uuid import UUID, uuid4

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ..domain.provision import (
    LineaProvision,
    ProvisionError,
    ProvisionMensual,
    TipoProvision,
)

# Porcentajes legales
PCT_CESANTIAS = Decimal("0.0833")  # 1/12
PCT_INTERESES_CESANTIAS = Decimal("0.01")  # 12%/12 = 1% mensual
PCT_PRIMA = Decimal("0.0833")  # 1/12
PCT_VACACIONES = Decimal("0.0417")  # 15/360

PORCENTAJES = {
    TipoProvision.CESANTIAS: PCT_CESANTIAS,
    TipoProvision.INTERESES_CESANTIAS: PCT_INTERESES_CESANTIAS,
    TipoProvision.PRIMA_SERVICIOS: PCT_PRIMA,
    TipoProvision.VACACIONES: PCT_VACACIONES,
}


@dataclass
class EmpleadoProvision:
    """Datos de un empleado necesarios para calcular provisiones."""

    vinculacion_id: UUID
    documento: str
    nombre: str
    salario_base: Decimal
    dias_laborados: int  # in the month (default 30)
    saldos_anteriores: dict  # {TipoProvision: Decimal}
    pagos_mes: dict  # {TipoProvision: Decimal} - payments made this month


class ProvisionService:
    """Servicio de calculo de provisiones mensuales."""

    def calcular_provisiones(
        self,
        tenant_id: UUID,
        periodo_id: UUID,
        anio: int,
        mes: int,
        fecha_cierre: date,
        empleados: Iterable[EmpleadoProvision],
    ) -> ProvisionMensual:
        """Calcula las provisiones mensuales para todos los empleados."""
        provision = ProvisionMensual(
            id=uuid4(),
            tenant_id=tenant_id,
            periodo_id=periodo_id,
            anio=anio,
            mes=mes,
            fecha_cierre=fecha_cierre,
        )

        for emp in empleados:
            ab = to_decimal(emp.salario_base)
            dias = emp.dias_laborados

            for tipo, pct in PORCENTAJES.items():
                saldo_ant = to_decimal(emp.saldos_anteriores.get(tipo, 0))
                pago_mes = to_decimal(emp.pagos_mes.get(tipo, 0))

                if tipo == TipoProvision.INTERESES_CESANTIAS:
                    # Intereses = 1% sobre saldo acumulado de cesantias
                    saldo_cesantias = to_decimal(
                        emp.saldos_anteriores.get(TipoProvision.CESANTIAS, 0)
                    )
                    base = saldo_cesantias
                else:
                    # Base = salario proporcional a dias laborados
                    base = round_ceiling_peso(ab * Decimal(dias) / Decimal("30"))

                causado = round_ceiling_peso(base * pct)
                nuevo_saldo = saldo_ant + causado - pago_mes

                provision.lineas.append(
                    LineaProvision(
                        vinculacion_id=emp.vinculacion_id,
                        documento=emp.documento,
                        nombre=emp.nombre,
                        salario_base=ab,
                        dias_laborados=dias,
                        tipo=tipo,
                        base_calculo=base,
                        porcentaje=pct,
                        valor_causado=causado,
                        saldo_anterior=saldo_ant,
                        pagos_mes=pago_mes,
                        nuevo_saldo=nuevo_saldo,
                    )
                )

        return provision

    def verificar_retirados_saldo_cero(
        self, provision: ProvisionMensual, retirados_ids: set[UUID]
    ) -> list[str]:
        """Verifica que empleados retirados tengan saldo cero."""
        alertas = []
        for linea in provision.lineas:
            if linea.vinculacion_id in retirados_ids and linea.nuevo_saldo != Decimal("0"):
                alertas.append(
                    f"{linea.documento} ({linea.tipo.value}): saldo {linea.nuevo_saldo} != 0"
                )
        return alertas
