"""M13 — AportesService: cálculo de aportes a seguridad social y parafiscales."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ..domain.tarifas import (
    CAP_IBC_SMLMV,
    PISO_IBC_SMLMV,
    TARIFA_CCF,
    TARIFA_ICBF,
    TARIFA_PENSION_EMPLEADO,
    TARIFA_PENSION_EMPLEADOR,
    TARIFA_SALUD_EMPLEADO,
    TARIFA_SALUD_EMPLEADOR,
    TARIFA_SALUD_PENSIONADO,
    TARIFA_SENA,
    UMBRAL_PARAFISCAL_SMLMV,
)


@dataclass
class AporteCalculado:
    concepto: str
    base: Decimal
    tarifa: Decimal
    valor: Decimal


@dataclass
class ResumenAportesEmpleado:
    ibc: Decimal
    salud_empleado: Decimal
    salud_empleador: Decimal
    pension_empleado: Decimal
    pension_empleador: Decimal
    fondo_solidaridad: Decimal
    arl: Decimal
    sena: Decimal
    icbf: Decimal
    ccf: Decimal


class AportesService:
    def calcular_aportes(
        self,
        ibc: Decimal,
        ab: Decimal,
        smlmv: Decimal,
        arl_tarifa: Decimal = Decimal("0.00522"),
        tarifas_fsp: list[tuple[Decimal, Decimal, Decimal]] | None = None,
    ) -> ResumenAportesEmpleado:
        ibc_d = to_decimal(ibc)
        ab_d = to_decimal(ab)
        smlmv_d = to_decimal(smlmv)
        arl_d = to_decimal(arl_tarifa)

        # LEGAL-01: defensa en profundidad piso/cap
        cap = smlmv_d * CAP_IBC_SMLMV
        piso = smlmv_d * PISO_IBC_SMLMV
        ibc_eff = min(max(ibc_d, piso), cap)

        salud_emp = round_ceiling_peso(ibc_eff * TARIFA_SALUD_EMPLEADO)
        salud_empr = round_ceiling_peso(ibc_eff * TARIFA_SALUD_EMPLEADOR)
        pens_emp = round_ceiling_peso(ibc_eff * TARIFA_PENSION_EMPLEADO)
        pens_empr = round_ceiling_peso(ibc_eff * TARIFA_PENSION_EMPLEADOR)
        arl = round_ceiling_peso(ibc_eff * arl_d)

        # Fondo de Solidaridad Pensional (Dto. 1833/2016, Art. 2.2.14.1.3)
        fsp = Decimal("0")
        n_smlmv = ibc_eff / smlmv_d if smlmv_d > 0 else Decimal("0")
        if tarifas_fsp:
            for desde, hasta, tarifa in tarifas_fsp:
                if desde <= n_smlmv < hasta:
                    fsp = round_ceiling_peso(ibc_eff * tarifa)
                    break
        elif n_smlmv >= 4:
            # Fallback hardcoded si no se pasan tarifas
            _fsp_ranges = [
                (4, 16, Decimal("0.01")), (16, 17, Decimal("0.012")),
                (17, 18, Decimal("0.014")), (18, 19, Decimal("0.016")),
                (19, 20, Decimal("0.018")), (20, 99, Decimal("0.02")),
            ]
            for desde, hasta, tarifa in _fsp_ranges:
                if desde <= n_smlmv < hasta:
                    fsp = round_ceiling_peso(ibc_eff * tarifa)
                    break

        # LEGAL-02: parafiscales SENA/ICBF exentos si AB estrictamente < 10 SMLMV
        aplica_parafiscal = not (ab_d < smlmv_d * UMBRAL_PARAFISCAL_SMLMV)
        sena = round_ceiling_peso(ibc_eff * TARIFA_SENA) if aplica_parafiscal else Decimal("0")
        icbf = round_ceiling_peso(ibc_eff * TARIFA_ICBF) if aplica_parafiscal else Decimal("0")
        # Caja de Compensación siempre aplica
        ccf = round_ceiling_peso(ibc_eff * TARIFA_CCF)

        return ResumenAportesEmpleado(
            ibc=ibc_eff,
            salud_empleado=salud_emp,
            salud_empleador=salud_empr,
            pension_empleado=pens_emp,
            pension_empleador=pens_empr,
            fondo_solidaridad=fsp,
            arl=arl,
            sena=sena,
            icbf=icbf,
            ccf=ccf,
        )

    def calcular_aporte_salud_pensionado(self, mesada: Decimal) -> Decimal:
        """LEGAL-09: pensionados cotizan 12% a salud (no 4%)."""
        m = to_decimal(mesada)
        return round_ceiling_peso(m * TARIFA_SALUD_PENSIONADO)
