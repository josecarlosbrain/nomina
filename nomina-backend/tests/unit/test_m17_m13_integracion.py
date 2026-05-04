"""M17 ↔ M13: integración de aportes de seguridad social en la pre-nómina.

Objetivo:
- `PreNominaService` debe consumir `AportesService` y agregar al snapshot las
  deducciones del empleado (salud 4% + pensión 4% sobre IBC) como parte de
  `total_deducciones` y por tanto del `neto`.
- El snapshot expone además los aportes del empleador calculados (para PILA),
  pero NO entran en devengos/deducciones del empleado.
- Se respeta LEGAL-01 piso/cap y LEGAL-02 para parafiscales (no aplican al neto
  del empleado; irían a PILA).
- Feature toggleable: si se pasa `aportes_service=None` al constructor, el
  comportamiento es el mismo que antes (compatibilidad con los 15 tests de M17).
"""
from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m02_motor.domain.concepto import Concepto, TipoConcepto
from nomina.modules.m02_motor.domain.contexto import ContextoEvaluacion
from nomina.modules.m13_pila.application.aportes_service import AportesService
from nomina.modules.m17_periodo.application.prenomina_service import PreNominaService
from nomina.modules.m17_periodo.domain.periodo import (
    EstadoPeriodo,
    Periodo,
    TipoPeriodo,
)

SMLMV = Decimal("1423500")


def _ctx(ab=Decimal("3000000")):
    return ContextoEvaluacion(
        vinculacion_id=uuid4(),
        periodo_id=uuid4(),
        fecha_corte=date(2026, 4, 30),
        AB=ab,
        dias_laborados=30,
        dias_periodo=30,
        SMLMV=SMLMV,
        UVT=Decimal("47065"),
        AUX_TRANSPORTE=Decimal("200000"),
        factor_promedio_6m=Decimal("1"),
        factor_promedio_12m=Decimal("1"),
        horas_extras_diurnas=Decimal("0"),
        horas_extras_nocturnas=Decimal("0"),
        horas_extras_dominicales_diurnas=Decimal("0"),
        horas_extras_dominicales_nocturnas=Decimal("0"),
        convencion_valores={},
        es_salario_integral=False,
    )


def _periodo():
    return Periodo(
        id=uuid4(),
        tenant_id=uuid4(),
        tipo_nomina_id=uuid4(),
        tipo=TipoPeriodo.MENSUAL,
        fecha_inicio=date(2026, 4, 1),
        fecha_fin=date(2026, 4, 30),
    )


def _sueldo():
    return Concepto(
        id=uuid4(),
        tenant_id=uuid4(),
        concept_code="SUELDO",
        concept_name="Sueldo básico",
        tipo=TipoConcepto.DEVENGO_SALARIAL,
        formula="AB",
        depends_on=[],
        priority=100,
        rounding_rule="CEILING_PESO",
        is_salary_factor=True,
        enters_ibc=True,
        enters_parafiscal_base=True,
        is_taxable=True,
        legal_basis="test",
        vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=None,
        applies_to_nomina_types=["EMPLEADO_PUBLICO"],
    )


def _embargo():
    return Concepto(
        id=uuid4(),
        tenant_id=uuid4(),
        concept_code="EMBARGO",
        concept_name="Embargo judicial",
        tipo=TipoConcepto.EMBARGO,
        formula="100000",
        depends_on=[],
        priority=800,
        rounding_rule="CEILING_PESO",
        is_salary_factor=False,
        enters_ibc=False,
        enters_parafiscal_base=False,
        is_taxable=False,
        legal_basis="test",
        vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=None,
        applies_to_nomina_types=["EMPLEADO_PUBLICO"],
    )


def _conceptos_sueldo():
    return [_sueldo()]


# ------------- Compatibilidad: sin aportes_service se comporta igual -------------

def test_compatibilidad_sin_aportes_service_no_agrega_deducciones():
    svc = PreNominaService()  # sin aportes_service
    r = svc.ejecutar(_periodo(), _conceptos_sueldo(), [_ctx()])
    assert len(r.snapshots) == 1
    snap = r.snapshots[0]
    assert snap.total_deducciones == Decimal("0")
    assert snap.neto == snap.total_devengos


# ------------- Con AportesService, deducciones del empleado aplican -------------

def test_con_aportes_service_agrega_salud_4_pct_y_pension_4_pct_al_neto():
    svc = PreNominaService(aportes_service=AportesService())
    r = svc.ejecutar(_periodo(), _conceptos_sueldo(), [_ctx(ab=Decimal("3000000"))])
    snap = r.snapshots[0]
    # salud empleado 4% + pensión empleado 4% sobre IBC (=3M)
    # 3M*0.04 = 120000 cada uno → 240000 deducciones
    assert snap.total_deducciones == Decimal("240000")
    assert snap.neto == snap.total_devengos - Decimal("240000")


def test_snapshot_expone_aportes_empleador_para_pila():
    svc = PreNominaService(aportes_service=AportesService())
    r = svc.ejecutar(_periodo(), _conceptos_sueldo(), [_ctx(ab=Decimal("3000000"))])
    snap = r.snapshots[0]
    # 3M * 0.085 = 255000 salud empleador, 3M * 0.12 = 360000 pensión empleador
    assert snap.aportes_empleador["salud"] == Decimal("255000")
    assert snap.aportes_empleador["pension"] == Decimal("360000")


def test_aportes_respetan_cap_IBC_25_SMLMV_LEGAL_01():
    """AB muy alto → IBC se capa en 25×SMLMV antes de calcular aportes."""
    svc = PreNominaService(aportes_service=AportesService())
    r = svc.ejecutar(_periodo(), _conceptos_sueldo(), [_ctx(ab=SMLMV * 30)])
    snap = r.snapshots[0]
    cap = SMLMV * 25
    esperado_salud_emp = (cap * Decimal("0.04")).quantize(Decimal("1"))
    # ROUND_CEILING puede sumar algunos pesos
    salud = snap.conceptos_aportes_empleado["salud"]
    assert abs(salud - esperado_salud_emp) <= Decimal("5")


def test_deducciones_del_empleado_suman_con_deducciones_de_formulas():
    """Si un concepto DEDUCCION ya aportaba algo, seguridad social se suma."""
    conceptos = [_sueldo(), _embargo()]
    svc = PreNominaService(aportes_service=AportesService())
    r = svc.ejecutar(_periodo(), conceptos, [_ctx(ab=Decimal("3000000"))])
    snap = r.snapshots[0]
    # 100000 embargo + 120000 salud + 120000 pension + FSP (0 si < 4 SMLMV)
    # AB=3M, SMLMV default=1423500, 3M/1.4235M ~= 2.1 SMLMV → no aplica FSP
    assert snap.total_deducciones == Decimal("340000")


def test_parafiscales_no_impactan_el_neto_del_empleado():
    """LEGAL-02: parafiscales son cargo del empleador; no deben tocar el neto."""
    svc = PreNominaService(aportes_service=AportesService())
    r = svc.ejecutar(_periodo(), _conceptos_sueldo(), [_ctx(ab=SMLMV * 15)])
    snap = r.snapshots[0]
    # Solo salud 4% + pensión 4% + FSP 1% del empleado deben estar en deducciones
    # FSP aplica porque IBC >= 4 SMLMV (es 15 SMLMV → tarifa 1%)
    esperado = (SMLMV * 15 * Decimal("0.09")).quantize(Decimal("1"))
    # permitimos <=5 pesos de ceiling
    assert abs(snap.total_deducciones - esperado) <= Decimal("5")
    # PILA del empleador sí incluye parafiscales
    assert snap.aportes_empleador["sena"] > Decimal("0")
    assert snap.aportes_empleador["icbf"] > Decimal("0")
