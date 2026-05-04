"""Tests M16 — Convenciones y Pactos Colectivos."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m16_convenciones.application.convencion_service import (
    ConvencionService,
)
from nomina.modules.m16_convenciones.domain.convencion import (
    AcuerdoColectivo,
    AfiliacionSindical,
    ConceptoConvencional,
    DepositoMinTrabajoVencidoError,
    EstadoAcuerdo,
    PactoExcedeConvencionError,
    PoblacionEmpleados,
    TipoAcuerdo,
    UMBRAL_EXTENSION,
)


def _acuerdo(tipo=TipoAcuerdo.CONVENCION, sind=None):
    return AcuerdoColectivo(
        id=uuid4(),
        tenant_id=uuid4(),
        tipo=tipo,
        nombre="CC Sindicato SINTRA-2026",
        sindicato_id=sind or uuid4(),
        fecha_suscripcion=date(2026, 1, 10),
        vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=date(2027, 12, 31),
        fecha_deposito_mintrabajo=None,
        radicado_mintrabajo=None,
    )


# --- Depósito MinTrabajo ---

def test_deposito_tardio_falla():
    a = _acuerdo()
    with pytest.raises(DepositoMinTrabajoVencidoError):
        a.depositar(date(2026, 3, 15), "RAD-001")


def test_deposito_a_tiempo_activa():
    a = _acuerdo()
    a.depositar(date(2026, 1, 20), "RAD-001")
    assert a.estado == EstadoAcuerdo.DEPOSITADO
    a.activar()
    assert a.estado == EstadoAcuerdo.VIGENTE


# --- Ultraactividad ---

def test_ultraactividad_al_vencer_sin_nueva_convencion():
    a = _acuerdo()
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    a.evaluar_vigencia(date(2028, 1, 15), nueva_convencion_firmada=False)
    assert a.estado == EstadoAcuerdo.ULTRAACTIVO


def test_vencido_cuando_hay_nueva():
    a = _acuerdo()
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    a.evaluar_vigencia(date(2028, 1, 15), nueva_convencion_firmada=True)
    assert a.estado == EstadoAcuerdo.VENCIDO


# --- Alertas RF-16.4 ---

def test_alerta_90_dias():
    a = _acuerdo()
    hoy = a.vigencia_hasta - __import__("datetime").timedelta(days=60)
    assert a.requiere_alerta_vencimiento(hoy) == "PRELIMINAR_90_DIAS"


def test_alerta_30_dias():
    a = _acuerdo()
    hoy = a.vigencia_hasta - __import__("datetime").timedelta(days=15)
    assert a.requiere_alerta_vencimiento(hoy) == "CRITICA_30_DIAS"


def test_sin_alerta_fuera_ventanas():
    a = _acuerdo()
    assert a.requiere_alerta_vencimiento(date(2026, 6, 1)) is None


# --- Cobertura ---

def test_beneficiario_por_afiliacion_directa():
    svc = ConvencionService()
    sind = uuid4()
    a = _acuerdo(sind=sind)
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    v_id = uuid4()
    af = AfiliacionSindical(vinculacion_id=v_id, sindicato_id=sind, desde=date(2026, 1, 1))
    pob = PoblacionEmpleados(total=100, por_sindicato={sind: 10})
    assert svc.es_beneficiario(v_id, a, [af], pob, date(2026, 6, 1))


def test_extension_automatica_por_sindicato_mayoritario():
    svc = ConvencionService()
    sind = uuid4()
    a = _acuerdo(sind=sind)
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    v_id = uuid4()  # no afiliado
    pob = PoblacionEmpleados(total=100, por_sindicato={sind: 40})  # 40% > 33.3%
    assert svc.es_beneficiario(v_id, a, [], pob, date(2026, 6, 1))


def test_no_beneficiario_si_sindicato_minoritario_y_no_afiliado():
    svc = ConvencionService()
    sind = uuid4()
    a = _acuerdo(sind=sind)
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    v_id = uuid4()
    pob = PoblacionEmpleados(total=100, por_sindicato={sind: 10})
    assert not svc.es_beneficiario(v_id, a, [], pob, date(2026, 6, 1))


# --- Cuota sindical extensión ---

def test_cuota_sindical_a_no_afiliado_beneficiado():
    svc = ConvencionService()
    sind = uuid4()
    a = _acuerdo(sind=sind)
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    v_id = uuid4()
    pob = PoblacionEmpleados(total=100, por_sindicato={sind: 40})
    cuota = svc.cuota_sindical_extension(
        v_id, a, [], pob, Decimal("30000"), date(2026, 6, 1)
    )
    assert cuota == Decimal("30000")


def test_cuota_cero_si_ya_afiliado():
    svc = ConvencionService()
    sind = uuid4()
    a = _acuerdo(sind=sind)
    a.depositar(date(2026, 1, 20), "R1")
    a.activar()
    v_id = uuid4()
    af = AfiliacionSindical(vinculacion_id=v_id, sindicato_id=sind, desde=date(2026, 1, 1))
    pob = PoblacionEmpleados(total=100, por_sindicato={sind: 40})
    assert (
        svc.cuota_sindical_extension(v_id, a, [af], pob, Decimal("30000"), date(2026, 6, 1))
        == Decimal("0")
    )


# --- Pacto vs convención ---

def test_pacto_no_puede_superar_convencion():
    svc = ConvencionService()
    cp = ConceptoConvencional(
        id=uuid4(), acuerdo_id=uuid4(), codigo="PRIMA_EXTRA",
        nombre="Prima extralegal", base_calculo="SALARIO_BASICO",
        formula="SALARIO*0.5", periodicidad="SEMESTRAL", constituye_salario=False,
    )
    cc = ConceptoConvencional(
        id=uuid4(), acuerdo_id=uuid4(), codigo="PRIMA_EXTRA",
        nombre="Prima extralegal", base_calculo="SALARIO_BASICO",
        formula="SALARIO*0.4", periodicidad="SEMESTRAL", constituye_salario=False,
    )
    with pytest.raises(PactoExcedeConvencionError):
        svc.validar_pacto_vs_convencion(cp, cc, Decimal("500000"), Decimal("400000"))


def test_pacto_menor_permite():
    svc = ConvencionService()
    cp = ConceptoConvencional(
        id=uuid4(), acuerdo_id=uuid4(), codigo="X", nombre="x",
        base_calculo="VALOR_FIJO", formula="100", periodicidad="MENSUAL",
        constituye_salario=False,
    )
    svc.validar_pacto_vs_convencion(cp, cp, Decimal("100000"), Decimal("200000"))


def test_umbral_extension():
    assert UMBRAL_EXTENSION == Decimal("0.333")
