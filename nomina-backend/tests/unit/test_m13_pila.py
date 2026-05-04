"""M13 — Seguridad Social y PILA (Planilla Integrada de Liquidación de Aportes).

Decisiones legales materializadas:
- LEGAL-01 (defensa en profundidad): IBC ≤ 25×SMLMV; IBC ≥ 1×SMLMV (piso salud/pensión).
- LEGAL-02 (parafiscales): SENA/ICBF/Caja exentos si AB < 10×SMLMV (Ley 1607/2012).
- LEGAL-08 (salud): aporte salud empleador 8.5% exento si decreto CREE aplica; en MVP se
  aplica la tarifa completa empleador (8.5%) y empleado (4.0%).
- LEGAL-09 (pensionados): aporte salud pensionado 12% (no 4%).
- Aportes ordinarios: pensión 16% (12 emp + 4 emp); salud 12.5% (8.5 emp + 4 emp);
  ARL variable por nivel de riesgo; parafiscales 9% (2 SENA + 3 ICBF + 4 CCF).
- PILA: planilla E (empleador), estructura mínima con tipo_cotizante, novedad, IBC,
  tarifa, valor aporte, y total consolidado por período.
- Redondeo: al peso con ROUND_CEILING.
"""
from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m13_pila.application.aportes_service import (
    AportesService,
    AporteCalculado,
    ResumenAportesEmpleado,
)
from nomina.modules.m13_pila.application.pila_service import (
    PilaService,
    LineaPila,
    PlanillaPila,
)
from nomina.modules.m13_pila.domain.tarifas import (
    TARIFA_SALUD_EMPLEADO,
    TARIFA_SALUD_EMPLEADOR,
    TARIFA_PENSION_EMPLEADO,
    TARIFA_PENSION_EMPLEADOR,
    TARIFA_SENA,
    TARIFA_ICBF,
    TARIFA_CCF,
    TARIFA_SALUD_PENSIONADO,
    CAP_IBC_SMLMV,
    PISO_IBC_SMLMV,
    UMBRAL_PARAFISCAL_SMLMV,
)

SMLMV = Decimal("1423500")


@pytest.fixture
def svc():
    return AportesService()


@pytest.fixture
def pila():
    return PilaService()


# ------------- Tarifas (constantes legales) -------------

def test_tarifas_salud_suman_12_5_pct():
    assert TARIFA_SALUD_EMPLEADO + TARIFA_SALUD_EMPLEADOR == Decimal("0.125")


def test_tarifas_pension_suman_16_pct():
    assert TARIFA_PENSION_EMPLEADO + TARIFA_PENSION_EMPLEADOR == Decimal("0.16")


def test_tarifa_parafiscales_9_pct():
    assert TARIFA_SENA + TARIFA_ICBF + TARIFA_CCF == Decimal("0.09")


def test_tarifa_salud_pensionado_es_12_pct_LEGAL_09():
    """LEGAL-09: 12% no 4%."""
    assert TARIFA_SALUD_PENSIONADO == Decimal("0.12")


def test_cap_ibc_25_smlmv():
    assert CAP_IBC_SMLMV == 25


def test_piso_ibc_1_smlmv():
    assert PISO_IBC_SMLMV == 1


def test_umbral_parafiscal_10_smlmv_LEGAL_02():
    assert UMBRAL_PARAFISCAL_SMLMV == 10


# ------------- Aportes empleado estándar -------------

def test_aporte_salud_empleado_4_pct(svc):
    r = svc.calcular_aportes(ibc=Decimal("2000000"), ab=Decimal("2000000"), smlmv=SMLMV)
    assert r.salud_empleado == Decimal("80000")  # 2M * 0.04


def test_aporte_salud_empleador_8_5_pct(svc):
    r = svc.calcular_aportes(ibc=Decimal("2000000"), ab=Decimal("2000000"), smlmv=SMLMV)
    assert r.salud_empleador == Decimal("170000")  # 2M * 0.085


def test_aporte_pension_empleado_4_pct(svc):
    r = svc.calcular_aportes(ibc=Decimal("2000000"), ab=Decimal("2000000"), smlmv=SMLMV)
    assert r.pension_empleado == Decimal("80000")


def test_aporte_pension_empleador_12_pct(svc):
    r = svc.calcular_aportes(ibc=Decimal("2000000"), ab=Decimal("2000000"), smlmv=SMLMV)
    assert r.pension_empleador == Decimal("240000")


# ------------- LEGAL-01 defensa en profundidad -------------

def test_ibc_capado_a_25_smlmv_LEGAL_01(svc):
    """IBC recibido arriba del cap se capa al calcular aportes (defensa en profundidad)."""
    ibc_enorme = SMLMV * 30
    r = svc.calcular_aportes(ibc=ibc_enorme, ab=ibc_enorme, smlmv=SMLMV)
    cap = SMLMV * 25
    # Tope al cap: salud empleado = cap * 0.04
    assert r.salud_empleado <= (cap * Decimal("0.04")).quantize(Decimal("1"))


def test_ibc_piso_1_smlmv_LEGAL_01(svc):
    """IBC menor a 1 SMLMV se sube al piso para salud/pensión."""
    r = svc.calcular_aportes(ibc=Decimal("500000"), ab=Decimal("500000"), smlmv=SMLMV)
    esperado_min = (SMLMV * Decimal("0.04")).quantize(Decimal("1"))
    assert r.salud_empleado >= esperado_min


# ------------- LEGAL-02 parafiscales exentos < 10 SMLMV -------------

def test_parafiscales_exentos_si_ab_menor_10_smlmv_LEGAL_02(svc):
    r = svc.calcular_aportes(ibc=SMLMV * 5, ab=SMLMV * 5, smlmv=SMLMV)
    assert r.sena == Decimal("0")
    assert r.icbf == Decimal("0")
    assert r.ccf > Decimal("0")  # Caja SIEMPRE se paga


def test_parafiscales_aplican_si_ab_mayor_o_igual_10_smlmv_LEGAL_02(svc):
    r = svc.calcular_aportes(ibc=SMLMV * 10, ab=SMLMV * 10, smlmv=SMLMV)
    assert r.sena > Decimal("0")
    assert r.icbf > Decimal("0")


def test_parafiscal_umbral_estricto_LEGAL_02(svc):
    """AB == 10 SMLMV: parafiscales aplican (umbral estricto '<')."""
    r = svc.calcular_aportes(ibc=SMLMV * 10, ab=SMLMV * 10, smlmv=SMLMV)
    assert r.sena == (SMLMV * 10 * TARIFA_SENA).quantize(Decimal("1"))


# ------------- ARL -------------

def test_arl_riesgo_1(svc):
    r = svc.calcular_aportes(
        ibc=Decimal("2000000"), ab=Decimal("2000000"), smlmv=SMLMV, arl_tarifa=Decimal("0.00522")
    )
    assert r.arl == Decimal("10440")  # 2M * 0.00522


# ------------- Redondeo ROUND_CEILING -------------

def test_redondeo_ceiling_al_peso(svc):
    # 2345678 * 0.04 = 93827.12 → CEILING → 93828
    r = svc.calcular_aportes(ibc=Decimal("2345678"), ab=SMLMV * 2, smlmv=SMLMV)
    assert r.salud_empleado == Decimal("93828")


def test_no_usa_float_interno(svc):
    with pytest.raises(TypeError):
        svc.calcular_aportes(ibc=1234567.0, ab=Decimal("2000000"), smlmv=SMLMV)


# ------------- Pensionado (LEGAL-09) -------------

def test_aporte_salud_pensionado_12_pct_LEGAL_09(svc):
    r = svc.calcular_aporte_salud_pensionado(mesada=Decimal("2000000"))
    assert r == Decimal("240000")  # 2M * 0.12


# ------------- PILA -------------

def test_pila_genera_linea_por_empleado(pila, svc):
    r1 = svc.calcular_aportes(ibc=SMLMV * 3, ab=SMLMV * 3, smlmv=SMLMV)
    r2 = svc.calcular_aportes(ibc=SMLMV * 12, ab=SMLMV * 12, smlmv=SMLMV)
    empleados = [
        ("001", "EMP001", r1),
        ("002", "EMP002", r2),
    ]
    planilla = pila.generar_planilla(
        periodo_id=uuid4(), tipo_planilla="E", empleados=empleados
    )
    assert len(planilla.lineas) == 2
    assert planilla.tipo_planilla == "E"


def test_pila_total_consolidado(pila, svc):
    r = svc.calcular_aportes(ibc=Decimal("2000000"), ab=Decimal("2000000"), smlmv=SMLMV)
    planilla = pila.generar_planilla(
        periodo_id=uuid4(), tipo_planilla="E", empleados=[("001", "EMP001", r)]
    )
    total = planilla.total_aportes()
    esperado = (
        r.salud_empleado + r.salud_empleador
        + r.pension_empleado + r.pension_empleador
        + r.arl + r.sena + r.icbf + r.ccf
    )
    assert total == esperado


def test_pila_linea_contiene_ibc_y_novedad(pila, svc):
    r = svc.calcular_aportes(ibc=SMLMV * 4, ab=SMLMV * 4, smlmv=SMLMV)
    planilla = pila.generar_planilla(
        periodo_id=uuid4(), tipo_planilla="E", empleados=[("001", "EMP001", r)]
    )
    linea = planilla.lineas[0]
    assert linea.ibc == SMLMV * 4
    assert linea.tipo_cotizante  # no vacío
    assert hasattr(linea, "novedad")
