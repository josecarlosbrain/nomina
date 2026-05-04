"""Tests M10 Libranzas — Ley 1527/2012."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m10_libranzas.application.libranza_service import (
    LibranzaService,
    TOPE_NETO,
)
from nomina.modules.m10_libranzas.domain.libranza import (
    CupoInsuficienteError,
    EstadoLibranza,
    LibranzaInvalidaError,
    Libranza,
    Periodicidad,
    TipoCuota,
    TransicionLibranzaInvalidaError,
)

_SHA = "b" * 64


def _lib(cuota, num="L1", dias_atras=30):
    from datetime import timedelta
    l = Libranza.registrar(
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        numero_operadora=num,
        codigo_runeol="RUNEOL001",
        operadora_nombre="Cooperativa Test",
        tipo_cuota=TipoCuota.FIJA,
        valor_cuota=Decimal(str(cuota)),
        cuotas_totales=24,
        fecha_primera_cuota=date(2026, 1, 15),
        periodicidad=Periodicidad.MENSUAL,
        cuenta_bancaria="900-999",
        autorizacion_hash=_SHA,
    )
    l.fecha_registro = date.today() - timedelta(days=dias_atras)
    l.activar()
    return l


# ----- Validaciones dominio -----

def test_autorizacion_hash_requerida():
    with pytest.raises(LibranzaInvalidaError):
        Libranza.registrar(
            tenant_id=uuid4(), vinculacion_id=uuid4(), numero_operadora="L1",
            codigo_runeol="R1", operadora_nombre="X", tipo_cuota=TipoCuota.FIJA,
            valor_cuota=Decimal("100000"), cuotas_totales=12,
            fecha_primera_cuota=date.today(), periodicidad=Periodicidad.MENSUAL,
            cuenta_bancaria="x", autorizacion_hash="short",
        )


def test_runeol_obligatorio():
    with pytest.raises(LibranzaInvalidaError):
        Libranza.registrar(
            tenant_id=uuid4(), vinculacion_id=uuid4(), numero_operadora="L1",
            codigo_runeol="", operadora_nombre="X", tipo_cuota=TipoCuota.FIJA,
            valor_cuota=Decimal("100000"), cuotas_totales=12,
            fecha_primera_cuota=date.today(), periodicidad=Periodicidad.MENSUAL,
            cuenta_bancaria="x", autorizacion_hash=_SHA,
        )


def test_cuotas_pagadas_incrementa_y_pasa_a_cumplida():
    l = _lib(100000)
    for _ in range(23):
        l.registrar_cuota_pagada()
    assert l.estado == EstadoLibranza.ACTIVA
    l.registrar_cuota_pagada()
    assert l.estado == EstadoLibranza.CUMPLIDA


# ----- Cupo 50% -----

def test_cupo_disponible_basico():
    svc = LibranzaService()
    cupo = svc.calcular_cupo_disponible(Decimal("2000000"), [])
    assert cupo == Decimal("1000000")


def test_cupo_resta_libranzas_activas():
    svc = LibranzaService()
    l = _lib(300000)
    cupo = svc.calcular_cupo_disponible(Decimal("2000000"), [l])
    assert cupo == Decimal("700000")


def test_validar_nueva_libranza_excede_cupo():
    svc = LibranzaService()
    l = _lib(600000)
    with pytest.raises(CupoInsuficienteError):
        svc.validar_nueva_libranza(Decimal("500000"), Decimal("2000000"), [l])


def test_validar_nueva_libranza_dentro_cupo():
    svc = LibranzaService()
    l = _lib(300000)
    svc.validar_nueva_libranza(Decimal("500000"), Decimal("2000000"), [l])


# ----- RF-10.3 suspensión automática -----

def test_suspension_automatica_de_la_mas_reciente():
    svc = LibranzaService()
    l_vieja = _lib(400000, num="VIEJA", dias_atras=365)
    l_reciente = _lib(700000, num="NUEVA", dias_atras=5)
    plan = svc.aplicar_periodo(Decimal("2000000"), [l_vieja, l_reciente])
    # Tope = 1_000_000. Vieja = 400k OK. Nueva 700k → total 1_100_000 > tope → SUSPENDIDA
    assert plan.total_descontado == Decimal("400000")
    assert l_reciente.estado == EstadoLibranza.SUSPENDIDA
    assert l_reciente.id in plan.suspendidas


# ----- RF-10.4 y RF-10.5 -----

def test_no_aplica_sobre_prestaciones():
    svc = LibranzaService()
    l = _lib(300000)
    plan = svc.aplicar_periodo(Decimal("5000000"), [l], es_prestacion=True)
    assert plan.total_descontado == Decimal("0")
    assert plan.aplicaciones[0].motivo == "NO_APLICA_PRESTACION"
    assert l.estado == EstadoLibranza.ACTIVA  # no se suspende, solo no se aplica


def test_no_aplica_sobre_auxilio_incapacidad():
    svc = LibranzaService()
    l = _lib(300000)
    plan = svc.aplicar_periodo(
        Decimal("1500000"), [l], es_auxilio_incapacidad=True
    )
    assert plan.total_descontado == Decimal("0")
    assert plan.aplicaciones[0].motivo == "NO_APLICA_INCAPACIDAD"


# ----- RF-10.6 reporte -----

def test_reporte_operadoras_agrupa_por_runeol():
    svc = LibranzaService()
    l1 = _lib(200000, num="A")
    l2 = _lib(150000, num="B")
    plan = svc.aplicar_periodo(Decimal("2000000"), [l1, l2])
    rep = svc.generar_reporte_operadoras(plan)
    assert "RUNEOL001" in rep
    assert len(rep["RUNEOL001"]) == 2


# ----- Máquina de estados -----

def test_no_registrar_cuota_en_suspendida():
    l = _lib(100000)
    l.suspender()
    with pytest.raises(TransicionLibranzaInvalidaError):
        l.registrar_cuota_pagada()


def test_reactivar_solo_desde_suspendida():
    l = _lib(100000)
    with pytest.raises(TransicionLibranzaInvalidaError):
        l.reactivar()


def test_constante_tope_neto():
    assert TOPE_NETO == Decimal("0.50")
