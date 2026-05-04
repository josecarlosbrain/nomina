"""Verifica que SnapshotEmpleado se persiste en liquidacion_empleado con
RNF-02 (inmutabilidad lógica vía snapshot_version) y RNF-03 (input_hash).
"""
from __future__ import annotations

import os
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from nomina.modules.m02_motor.application.engine import MotorConceptos
from nomina.modules.m02_motor.domain.concepto import Concepto, TipoConcepto
from nomina.modules.m02_motor.domain.contexto import ContextoEvaluacion
from nomina.modules.m02_motor.infrastructure.orm_models import (
    LiquidacionEmpleadoModel,
)
from nomina.modules.m17_periodo.application.prenomina_service import (
    PreNominaService,
)
from nomina.modules.m17_periodo.domain.periodo import Periodo, TipoPeriodo
from nomina.modules.m17_periodo.infrastructure.snapshot_repository import (
    SnapshotRepository,
)

pytestmark = pytest.mark.integration

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql+asyncpg://nomina:nomina@localhost:5432/nomina"
)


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


def _conceptos():
    return [
        Concepto(
            id=uuid4(),
            tenant_id=uuid4(),
            concept_code="SUELDO",
            concept_name="Sueldo base",
            tipo=TipoConcepto.DEVENGO_SALARIAL,
            formula="AB",
            depends_on=[],
            priority=100,
            rounding_rule="CEILING",
            is_salary_factor=True,
            enters_ibc=True,
            enters_parafiscal_base=True,
            is_taxable=True,
            legal_basis="CST art. 127",
            vigencia_desde=date(2020, 1, 1),
            vigencia_hasta=None,
            applies_to_nomina_types=["PLANTA_PERMANENTE"],
        ),
    ]


@pytest.fixture
async def session_factory():
    eng = create_async_engine(DATABASE_URL, future=True)
    try:
        yield async_sessionmaker(eng, expire_on_commit=False)
    finally:
        await eng.dispose()


async def test_snapshot_persistido_con_input_hash(session_factory):
    tenant_id = uuid4()
    periodo = Periodo(
        id=uuid4(),
        tenant_id=tenant_id,
        tipo_nomina_id=uuid4(),
        tipo=TipoPeriodo.MENSUAL,
        fecha_inicio=date(2026, 4, 1),
        fecha_fin=date(2026, 4, 30),
    )
    vinc1, vinc2 = uuid4(), uuid4()
    contextos = [_ctx(vinc1, periodo.id), _ctx(vinc2, periodo.id)]

    svc = PreNominaService(motor=MotorConceptos())
    resultado = svc.ejecutar(periodo, _conceptos(), contextos)
    assert resultado.puede_cerrar()
    assert len(resultado.snapshots) == 2

    async with session_factory() as s:
        await s.execute(text(f"SET LOCAL app.tenant_id = '{tenant_id}'"))
        repo = SnapshotRepository(s, tenant_id=tenant_id)
        n = await repo.persistir(resultado=resultado, ejecutado_por=uuid4())
        await s.commit()
        assert n == 2

    async with session_factory() as s:
        await s.execute(text(f"SET LOCAL app.tenant_id = '{tenant_id}'"))
        rows = (
            await s.execute(
                select(LiquidacionEmpleadoModel).where(
                    LiquidacionEmpleadoModel.periodo_id == periodo.id
                )
            )
        ).scalars().all()
        assert len(rows) == 2
        assert {r.snapshot_version for r in rows} == {1}
        assert all(len(r.input_hash) == 64 for r in rows)
        assert all(r.estado == "PRE_NOMINA" for r in rows)


async def test_segundo_snapshot_incrementa_version(session_factory):
    tenant_id = uuid4()
    periodo = Periodo(
        id=uuid4(),
        tenant_id=tenant_id,
        tipo_nomina_id=uuid4(),
        tipo=TipoPeriodo.MENSUAL,
        fecha_inicio=date(2026, 5, 1),
        fecha_fin=date(2026, 5, 31),
    )
    vinc = uuid4()
    contextos = [_ctx(vinc, periodo.id)]
    svc = PreNominaService(motor=MotorConceptos())

    async with session_factory() as s:
        await s.execute(text(f"SET LOCAL app.tenant_id = '{tenant_id}'"))
        repo = SnapshotRepository(s, tenant_id=tenant_id)
        await repo.persistir(
            resultado=svc.ejecutar(periodo, _conceptos(), contextos),
            ejecutado_por=uuid4(),
        )
        await repo.persistir(
            resultado=svc.ejecutar(periodo, _conceptos(), contextos),
            ejecutado_por=uuid4(),
        )
        await s.commit()

        rows = (
            await s.execute(
                select(LiquidacionEmpleadoModel).where(
                    LiquidacionEmpleadoModel.periodo_id == periodo.id,
                    LiquidacionEmpleadoModel.vinculacion_id == vinc,
                )
            )
        ).scalars().all()
        versions = sorted(r.snapshot_version for r in rows)
        assert versions == [1, 2]
