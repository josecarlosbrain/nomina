"""M05 — TipoNominaService con LEGAL-09, LEGAL-10, LEGAL-11.

- **LEGAL-09**: pensionados pagan 12% salud sobre mesada (Art. 204 Ley 100).
  El S2 deprecado usaba 4% (tarifa de activo). Corregido.
- **LEGAL-10**: mesada 14 SOLO aplica a pensionados del RPM con derecho causado
  antes del 31-jul-2011 y con mesada ≤ 3×SMLMV (AL 01/2005 art. 1 transitorio).
- **LEGAL-11**: aprendices SENA MVP simplificado — sin aportes a salud/pensión,
  solo ARL riesgo I. Warning LEGAL-DEBT-01 queda registrado en el resumen.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Optional
from uuid import uuid4

from ...m02_motor.domain.arithmetic import round_ceiling_peso
from ..domain.exceptions import MesadaCatorceNoAplicaError
from ..domain.tipo_nomina import (
    Pensionado,
    RegimenPensional,
    TipoNomina,
    TipoNominaCodigo,
)

FECHA_CORTE_MESADA_14 = date(2011, 7, 31)  # AL 01/2005 art. 1 transitorio
LIMITE_MESADA_14_SMLMV = 3
TARIFA_SALUD_PENSIONADO = Decimal("0.12")   # LEGAL-09
TARIFA_SALUD_ACTIVO = Decimal("0.04")
TARIFA_PENSION_ACTIVO = Decimal("0.04")
TARIFA_ARL_RIESGO_I = Decimal("0.00522")


@dataclass
class ResumenAportes:
    salud: Decimal = Decimal("0")
    pension: Decimal = Decimal("0")
    arl: Decimal = Decimal("0")
    warnings: list[str] = field(default_factory=list)


class TipoNominaService:

    # --- catálogo ---

    def catalogo_mvp(self) -> list[TipoNomina]:
        tenant = uuid4()
        return [
            TipoNomina(uuid4(), tenant, TipoNominaCodigo.EMPLEADO_PUBLICO.value,
                       "Empleado público", "MENSUAL"),
            TipoNomina(uuid4(), tenant, TipoNominaCodigo.PENSIONADO.value,
                       "Pensionado", "MENSUAL"),
            TipoNomina(uuid4(), tenant, TipoNominaCodigo.APRENDIZ_SENA.value,
                       "Aprendiz SENA", "MENSUAL"),
        ]

    # --- LEGAL-09: salud pensionado 12% ---

    def calcular_aporte_salud_pensionado(self, mesada: Decimal) -> Decimal:
        return round_ceiling_peso(Decimal(mesada) * TARIFA_SALUD_PENSIONADO)

    # --- LEGAL-10: mesada 14 ---

    def aplica_mesada_catorce(
        self, p: Pensionado, smlmv: Optional[Decimal] = None
    ) -> bool:
        if p.regimen != RegimenPensional.RPM:
            return False
        if p.fecha_reconocimiento > FECHA_CORTE_MESADA_14:
            return False
        if smlmv is not None and p.mesada > smlmv * LIMITE_MESADA_14_SMLMV:
            return False
        return True

    def calcular_mesada_catorce(
        self, p: Pensionado, smlmv: Optional[Decimal] = None
    ) -> Decimal:
        if not self.aplica_mesada_catorce(p, smlmv):
            raise MesadaCatorceNoAplicaError(
                f"Mesada 14 no aplica para pensionado {p.vinculacion_id}"
            )
        return p.mesada

    # --- LEGAL-11: aprendices SENA ---

    def calcular_aportes_aprendiz_sena(
        self,
        apoyo_sostenimiento: Decimal,
        tarifa_arl: Decimal = TARIFA_ARL_RIESGO_I,
    ) -> ResumenAportes:
        arl = round_ceiling_peso(Decimal(apoyo_sostenimiento) * Decimal(tarifa_arl))
        return ResumenAportes(
            salud=Decimal("0"),
            pension=Decimal("0"),
            arl=arl,
            warnings=[
                "LEGAL-DEBT-01: aprendices SENA en MVP sin aportes salud/pensión. "
                "Revisar Ley 789/2002 art. 30 y Decreto 933/2003 para tratamiento "
                "completo post-MVP (fase de contractualidad vs lectiva)."
            ],
        )

    # --- empleado público ---

    def calcular_aportes_empleado_publico(self, ibc: Decimal) -> ResumenAportes:
        return ResumenAportes(
            salud=round_ceiling_peso(Decimal(ibc) * TARIFA_SALUD_ACTIVO),
            pension=round_ceiling_peso(Decimal(ibc) * TARIFA_PENSION_ACTIVO),
            arl=Decimal("0"),  # asumido por el empleador
            warnings=[],
        )
