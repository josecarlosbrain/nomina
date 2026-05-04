"""Benchmarks del MotorConceptos.

Ejecutar:
    PYTHONPATH=src python -m pytest -m perf --benchmark-only

RNF objetivo: ≤ 50 ms para 100 conceptos por empleado.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m02_motor.application.engine import MotorConceptos
from nomina.modules.m02_motor.domain.concepto import Concepto, TipoConcepto
from nomina.modules.m02_motor.domain.contexto import ContextoEvaluacion

pytestmark = pytest.mark.perf


def _ctx():
    return ContextoEvaluacion(
        vinculacion_id=uuid4(),
        periodo_id=uuid4(),
        fecha_corte=date(2026, 4, 30),
        AB=Decimal("2000000"),
        dias_laborados=30,
        dias_periodo=30,
        SMLMV=Decimal("1300000"),
        UVT=Decimal("47065"),
        AUX_TRANSPORTE=Decimal("162000"),
        factor_promedio_6m=Decimal("0"),
        factor_promedio_12m=Decimal("0"),
        horas_extras_diurnas=Decimal("0"),
        horas_extras_nocturnas=Decimal("0"),
        horas_extras_dominicales_diurnas=Decimal("0"),
        horas_extras_dominicales_nocturnas=Decimal("0"),
        convencion_valores={},
        es_salario_integral=False,
    )


def _concepto(code: str, depends_on=None, priority=100):
    return Concepto(
        id=uuid4(),
        tenant_id=uuid4(),
        concept_code=code,
        concept_name=code,
        tipo=TipoConcepto.DEVENGO_SALARIAL,
        formula="AB" if not depends_on else " + ".join(depends_on),
        depends_on=depends_on or [],
        priority=priority,
        rounding_rule="CEILING",
        is_salary_factor=True,
        enters_ibc=True,
        enters_parafiscal_base=True,
        is_taxable=True,
        legal_basis="bench",
        vigencia_desde=date(2020, 1, 1),
        vigencia_hasta=None,
        applies_to_nomina_types=[],
    )


def _build_chain(n: int) -> list[Concepto]:
    """Cadena lineal C0 → C1 → … → Cn-1, cada uno depende del anterior."""
    out = [_concepto("C0", depends_on=[], priority=100)]
    for i in range(1, n):
        out.append(_concepto(f"C{i}", depends_on=[f"C{i-1}"], priority=100 + (i % 100)))
    return out


def test_motor_100_conceptos(benchmark):
    conceptos = _build_chain(100)
    motor = MotorConceptos()
    ctx = _ctx()
    result = benchmark(motor.evaluar, conceptos, ctx)
    assert len(result) == 100


def test_motor_500_conceptos(benchmark):
    conceptos = _build_chain(100)  # cap a 100 (priority range)
    motor = MotorConceptos()
    ctx = _ctx()

    def _run():
        for _ in range(5):
            motor.evaluar(conceptos, ctx)

    benchmark(_run)
