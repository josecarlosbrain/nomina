"""M02 — Motor: topo sort, contexto, IBC, CRIT-02/03, LEGAL-01/02/03/08."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m02_motor.application.engine import MotorConceptos
from nomina.modules.m02_motor.application.ibc_calculator import (
    aux_transporte_aplica,
    calcular_ibc,
    parafiscal_aplica,
)
from nomina.modules.m02_motor.domain.concepto import (
    Concepto,
    ConceptoInmutableError,
    PriorityFueraDeRangoError,
    TipoConcepto,
)
from nomina.modules.m02_motor.domain.contexto import ContextoEvaluacion
from nomina.modules.m02_motor.domain.exceptions import CicloDetectadoError
from nomina.modules.m02_motor.domain.topo import topological_sort


SMLMV = Decimal("1300000")
UVT = Decimal("47065")
AUX = Decimal("162000")


def _ctx(ab, dias_laborados=30, es_integral=False, smlmv=SMLMV):
    return ContextoEvaluacion(
        vinculacion_id=uuid4(),
        periodo_id=uuid4(),
        fecha_corte=date(2026, 4, 30),
        AB=Decimal(str(ab)),
        dias_laborados=dias_laborados,
        dias_periodo=30,
        SMLMV=smlmv,
        UVT=UVT,
        AUX_TRANSPORTE=AUX,
        factor_promedio_6m=Decimal("0"),
        factor_promedio_12m=Decimal("0"),
        horas_extras_diurnas=Decimal("0"),
        horas_extras_nocturnas=Decimal("0"),
        horas_extras_dominicales_diurnas=Decimal("0"),
        horas_extras_dominicales_nocturnas=Decimal("0"),
        convencion_valores={},
        es_salario_integral=es_integral,
    )


def _concepto(code, formula, depends=None, tipo=TipoConcepto.DEVENGO_SALARIAL, priority=100):
    return Concepto(
        id=uuid4(),
        tenant_id=uuid4(),
        concept_code=code,
        concept_name=code,
        tipo=tipo,
        formula=formula,
        depends_on=depends or [],
        priority=priority,
        rounding_rule="CEILING_PESO",
        is_salary_factor=True,
        enters_ibc=True,
        enters_parafiscal_base=True,
        is_taxable=True,
        legal_basis="test",
        vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=None,
        applies_to_nomina_types=["GENERAL"],
    )


# ---- Concepto invariantes ----

def test_concepto_priority_fuera_de_rango_devengo():
    with pytest.raises(PriorityFueraDeRangoError):
        _concepto("X", "AB", priority=999, tipo=TipoConcepto.DEVENGO_SALARIAL)


def test_concepto_no_autoreferencia():
    with pytest.raises(Exception):
        _concepto("SUELDO", "AB", depends=["SUELDO"])


def test_concepto_inmutable_si_cerrado():
    c = _concepto("SUELDO", "AB")
    c.marcar_usado_en_cierre()
    with pytest.raises(ConceptoInmutableError):
        c.actualizar_formula("AB * 1.1")


# ---- Topological sort ----

def test_topo_sort_orden_dependencia():
    a = _concepto("A", "AB", priority=100)
    b = _concepto("B", "A + 1", depends=["A"], priority=110)
    c = _concepto("C", "B + 1", depends=["B"], priority=120)
    orden = topological_sort([c, a, b])
    codigos = [x.concept_code for x in orden]
    assert codigos.index("A") < codigos.index("B") < codigos.index("C")


def test_topo_sort_detecta_ciclo():
    a = _concepto("A", "B", depends=["B"], priority=100)
    b = _concepto("B", "A", depends=["A"], priority=110)
    with pytest.raises(CicloDetectadoError) as exc:
        topological_sort([a, b])
    assert "A" in str(exc.value) or "B" in str(exc.value)


def test_topo_sort_tiebreak_por_priority():
    a = _concepto("A", "AB", priority=100)
    b = _concepto("B", "AB", priority=110)
    orden = topological_sort([b, a])
    assert orden[0].concept_code == "A"


# ---- Contexto / hash ----

def test_contexto_hash_determinista():
    c1 = _ctx(2000000)
    c2 = ContextoEvaluacion(**{**c1.__dict__})
    assert c1.hash() == c2.hash()


def test_contexto_hash_distinto_si_input_cambia():
    c1 = _ctx(2000000)
    c2 = _ctx(2000001)
    assert c1.hash() != c2.hash()


# ---- IBC: CRIT-02 + LEGAL-01 ----

def test_ibc_salario_minimo_exacto_tc01():
    ctx = _ctx(SMLMV)
    assert calcular_ibc(ctx) == SMLMV


def test_ibc_cap_25_smlmv_tc02_CRIT_02():
    """CRIT-02 / LEGAL-01: salario > 25×SMLMV → IBC = 25×SMLMV."""
    ctx = _ctx(SMLMV * 30)
    cap = SMLMV * 25
    assert calcular_ibc(ctx) == cap


def test_ibc_salario_integral_70pct_tc03():
    ctx = _ctx(SMLMV * 15, es_integral=True)
    esperado = (SMLMV * 15 * Decimal("0.70")).quantize(Decimal("1"))
    # 70% del integral, también sujeto a cap
    assert calcular_ibc(ctx) <= SMLMV * 25
    assert calcular_ibc(ctx) == min(esperado, SMLMV * 25)


def test_ibc_integral_alto_tambien_aplica_cap():
    ctx = _ctx(SMLMV * 50, es_integral=True)
    assert calcular_ibc(ctx) == SMLMV * 25


# ---- LEGAL-02 / TC-07 parafiscal estricto ----

def test_parafiscal_aplica_estricto_menor_10_smlmv():
    assert parafiscal_aplica(SMLMV * 9, SMLMV) is True


def test_parafiscal_NO_aplica_en_exactamente_10_smlmv_LEGAL_02():
    """LEGAL-02: exoneración estricta < 10 SMLMV; en 10 ya paga."""
    assert parafiscal_aplica(SMLMV * 10, SMLMV) is False


# ---- LEGAL-03 / TC-08 aux transporte estricto ----

def test_aux_transporte_aplica_estricto_menor_2_smlmv():
    assert aux_transporte_aplica(SMLMV, SMLMV) is True
    assert aux_transporte_aplica(SMLMV + 1, SMLMV) is True


def test_aux_transporte_NO_aplica_en_exactamente_2_smlmv_LEGAL_03():
    assert aux_transporte_aplica(SMLMV * 2, SMLMV) is False


# ---- CRIT-03 doble redondeo ----

def test_motor_no_dobla_redondeo_CRIT_03():
    """CRIT-03: el motor redondea solo el resultado final del concepto, NO los intermedios.
    Si redondeáramos cada subexpresión, AB * 0.04 luego * 12 daría distinto."""
    motor = MotorConceptos()
    # AB = 1000050. 4% = 40002.0  → 40002 (ceiling). *12 = 480024.
    # Si dobláramos: 40002 (intermedio ceiling) * 12 = 480024. Coincide.
    # Caso donde sí divergen:
    # AB = 1234567 → AB/30 = 41152.2333... ceiling intermedio = 41153 → *15 = 617295
    # Sin doble redondeo: 1234567/30 *15 = 617283.5 → ceiling = 617284
    c = _concepto("PROP", "(AB / 30) * 15")
    ctx = _ctx(1234567)
    res = motor.evaluar([c], ctx)
    assert res["PROP"] == Decimal("617284")


# ---- Motor end-to-end ----

def test_motor_evalua_dependencias_en_orden():
    sueldo = _concepto("SUELDO", "AB", priority=100)
    salud = _concepto(
        "SALUD",
        "SUELDO * 0.04",
        depends=["SUELDO"],
        tipo=TipoConcepto.DEDUCCION_OBLIGATORIA,
        priority=600,
    )
    motor = MotorConceptos()
    ctx = _ctx(2000000)
    res = motor.evaluar([salud, sueldo], ctx)
    assert res["SUELDO"] == Decimal("2000000")
    assert res["SALUD"] == Decimal("80000")


def test_motor_idempotente_RNF_03():
    motor = MotorConceptos()
    c = _concepto("X", "AB * 0.085 + 1234.56")
    ctx = _ctx(2500000)
    r1 = motor.evaluar([c], ctx)
    r2 = motor.evaluar([c], ctx)
    r3 = motor.evaluar([c], ctx)
    assert r1 == r2 == r3
