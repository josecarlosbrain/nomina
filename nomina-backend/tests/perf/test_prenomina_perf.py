"""Benchmark de PreNominaService.

RNF objetivo: 10k empleados / 20 s para 30 conceptos cada uno.
Este test corre con 1k empleados (8x más rápido en wall-clock CI).
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m02_motor.application.engine import MotorConceptos
from nomina.modules.m02_motor.domain.concepto import Concepto, TipoConcepto
from nomina.modules.m02_motor.domain.contexto import ContextoEvaluacion
from nomina.modules.m17_periodo.application.prenomina_service import (
    PreNominaService,
)
from nomina.modules.m17_periodo.domain.periodo import Periodo, TipoPeriodo

pytestmark = pytest.mark.perf


def _ctx(vinc_id, periodo_id):
    return ContextoEvaluacion(
        vinculacion_id=vinc_id,
        periodo_id=periodo_id,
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


def _build_30_conceptos():
    out = []
    for i in range(30):
        out.append(
            Concepto(
                id=uuid4(),
                tenant_id=uuid4(),
                concept_code=f"C{i:02d}",
                concept_name=f"C{i:02d}",
                tipo=TipoConcepto.DEVENGO_SALARIAL,
                formula="AB" if i == 0 else f"C{i-1:02d}",
                depends_on=[] if i == 0 else [f"C{i-1:02d}"],
                priority=100 + i,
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
        )
    return out


def test_prenomina_1k_empleados_30_conceptos(benchmark):
    periodo = Periodo(
        id=uuid4(),
        tenant_id=uuid4(),
        tipo_nomina_id=uuid4(),
        tipo=TipoPeriodo.MENSUAL,
        fecha_inicio=date(2026, 4, 1),
        fecha_fin=date(2026, 4, 30),
    )
    conceptos = _build_30_conceptos()
    contextos = [_ctx(uuid4(), periodo.id) for _ in range(1000)]
    svc = PreNominaService(motor=MotorConceptos())

    def _run():
        return svc.ejecutar(periodo, conceptos, contextos)

    result = benchmark(_run)
    assert len(result.snapshots) == 1000
