"""M17 — Período y Pre-nómina: máquina de estados, LEGAL-01 sentinel period-level."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m02_motor.domain.concepto import Concepto, TipoConcepto
from nomina.modules.m02_motor.domain.contexto import ContextoEvaluacion
from nomina.modules.m17_periodo.application.prenomina_service import (
    PreNominaService,
    SentinelIBCViolationError,
)
from nomina.modules.m17_periodo.domain.exceptions import (
    PeriodoEstadoInvalidoError,
    PeriodoFechaInvalidaError,
)
from nomina.modules.m17_periodo.domain.periodo import (
    EstadoPeriodo,
    Periodo,
    TipoPeriodo,
)

SMLMV = Decimal("1300000")


def _periodo(ini=date(2026, 4, 1), fin=date(2026, 4, 30), estado=EstadoPeriodo.ABIERTO):
    return Periodo(
        id=uuid4(),
        tenant_id=uuid4(),
        tipo_nomina_id=uuid4(),
        tipo=TipoPeriodo.MENSUAL,
        fecha_inicio=ini,
        fecha_fin=fin,
        estado=estado,
    )


def _ctx(ab, vinc_id=None):
    return ContextoEvaluacion(
        vinculacion_id=vinc_id or uuid4(),
        periodo_id=uuid4(),
        fecha_corte=date(2026, 4, 30),
        AB=Decimal(str(ab)),
        dias_laborados=30,
        dias_periodo=30,
        SMLMV=SMLMV,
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


def _concepto_sueldo():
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


# ---- Periodo entity ----

def test_periodo_fecha_fin_menor_inicio_rechaza():
    with pytest.raises(PeriodoFechaInvalidaError):
        _periodo(date(2026, 4, 30), date(2026, 4, 1))


def test_periodo_estado_inicial_abierto():
    p = _periodo()
    assert p.estado == EstadoPeriodo.ABIERTO


def test_periodo_transicion_abierto_a_pre_nomina():
    p = _periodo()
    p.marcar_pre_nomina()
    assert p.estado == EstadoPeriodo.PRE_NOMINA


def test_periodo_transicion_pre_nomina_a_aprobado():
    p = _periodo(estado=EstadoPeriodo.PRE_NOMINA)
    p.aprobar()
    assert p.estado == EstadoPeriodo.APROBADO


def test_periodo_transicion_aprobado_a_autorizada_a_cerrado():
    p = _periodo(estado=EstadoPeriodo.APROBADO)
    p.autorizar()
    assert p.estado == EstadoPeriodo.AUTORIZADA
    p.cerrar()
    assert p.estado == EstadoPeriodo.CERRADO


def test_periodo_no_se_puede_cerrar_abierto():
    p = _periodo()
    with pytest.raises(PeriodoEstadoInvalidoError):
        p.cerrar()


def test_periodo_no_se_puede_reabrir_cerrado():
    p = _periodo(estado=EstadoPeriodo.CERRADO)
    with pytest.raises(PeriodoEstadoInvalidoError):
        p.marcar_pre_nomina()


# ---- PreNominaService: ejecución por período ----

def test_pre_nomina_evalua_todos_los_empleados_del_periodo():
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    conceptos = [_concepto_sueldo()]
    contextos = [_ctx(2000000) for _ in range(3)]
    resultado = svc.ejecutar(p, conceptos, contextos)
    assert len(resultado.snapshots) == 3
    assert all(s.conceptos["SUELDO"] == Decimal("2000000") for s in resultado.snapshots)
    assert resultado.errores == []


def test_pre_nomina_un_empleado_falla_no_aborta_periodo_BR_M02_09():
    """Si un empleado falla, el resto continúa; el período tiene errores[] y no puede cerrarse."""
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    # Concepto con fórmula inválida (división por cero)
    malo = Concepto(
        id=uuid4(), tenant_id=uuid4(), concept_code="BAD", concept_name="B",
        tipo=TipoConcepto.DEVENGO_SALARIAL, formula="AB / 0", depends_on=[],
        priority=100, rounding_rule="CEILING_PESO", is_salary_factor=True,
        enters_ibc=False, enters_parafiscal_base=False, is_taxable=False,
        legal_basis="x", vigencia_desde=date(2026, 1, 1), vigencia_hasta=None,
        applies_to_nomina_types=["EMPLEADO_PUBLICO"],
    )
    contextos = [_ctx(2000000), _ctx(3000000)]
    resultado = svc.ejecutar(p, [malo], contextos)
    assert len(resultado.errores) == 2
    assert len(resultado.snapshots) == 0  # ambos fallaron
    assert all("BAD" in e.concept_code for e in resultado.errores)


def test_pre_nomina_bloquea_cierre_si_hay_errores():
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    # Simular resultado con errores
    resultado = svc.crear_resultado_vacio(p)
    resultado.agregar_error(uuid4(), "BAD", "División por cero")
    assert resultado.puede_cerrar() is False
    with pytest.raises(PeriodoEstadoInvalidoError):
        svc.aprobar_periodo(p, resultado)


def test_pre_nomina_permite_cierre_sin_errores():
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    conceptos = [_concepto_sueldo()]
    contextos = [_ctx(2000000)]
    resultado = svc.ejecutar(p, conceptos, contextos)
    assert resultado.puede_cerrar() is True
    svc.aprobar_periodo(p, resultado)
    assert p.estado == EstadoPeriodo.APROBADO


# ---- LEGAL-01 sentinel period-level ----

def test_LEGAL_01_sentinel_period_level_bloquea_si_algun_snapshot_viola_cap_ibc():
    """LEGAL-01 sentinel a nivel de período: al consolidar la pre-nómina,
    se valida que NINGÚN snapshot tenga IBC > 25×SMLMV. Si alguno lo viola,
    el período no puede avanzar a APROBADO (defensa en profundidad)."""
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    conceptos = [_concepto_sueldo()]
    # AB = 30×SMLMV — el IBC debe quedar capped a 25×SMLMV en el snapshot
    contextos = [_ctx(SMLMV * 30)]
    resultado = svc.ejecutar(p, conceptos, contextos)
    # La regla CRIT-02 ya aplicó en calcular_ibc; el sentinel verifica que se cumplió
    assert svc.verificar_sentinel_ibc(resultado, smlmv=SMLMV) is True


def test_LEGAL_01_sentinel_detecta_si_snapshot_fue_manipulado():
    """Si un snapshot en memoria tiene IBC > 25×SMLMV (por corrupción/bug),
    el sentinel lanza SentinelIBCViolationError ANTES de persistir."""
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    resultado = svc.crear_resultado_vacio(p)
    # Inyectar snapshot manipulado con IBC > cap
    from nomina.modules.m17_periodo.application.prenomina_service import SnapshotEmpleado
    resultado.snapshots.append(
        SnapshotEmpleado(
            vinculacion_id=uuid4(),
            conceptos={"SUELDO": SMLMV * 30},
            ibc=SMLMV * 26,  # violación
            total_devengos=SMLMV * 30,
            total_deducciones=Decimal("0"),
            neto=SMLMV * 30,
        )
    )
    with pytest.raises(SentinelIBCViolationError) as exc:
        svc.verificar_sentinel_ibc(resultado, smlmv=SMLMV)
    assert "IBC" in str(exc.value)
    assert "25" in str(exc.value)


def test_resultado_totaliza_devengos_deducciones_neto():
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    conceptos = [_concepto_sueldo()]
    contextos = [_ctx(2000000), _ctx(3000000)]
    resultado = svc.ejecutar(p, conceptos, contextos)
    totales = resultado.totales_periodo()
    assert totales["total_devengos"] == Decimal("5000000")


def test_input_hash_guardado_por_snapshot():
    """Cada snapshot debe tener input_hash para RNF-03 / idempotencia."""
    svc = PreNominaService()
    p = _periodo()
    p.marcar_pre_nomina()
    conceptos = [_concepto_sueldo()]
    ctx = _ctx(2000000)
    resultado = svc.ejecutar(p, conceptos, [ctx])
    assert resultado.snapshots[0].input_hash == ctx.hash()
