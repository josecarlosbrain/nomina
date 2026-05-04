"""Tests M11 Embargos — decisiones legales CST art. 154-156, Ley 1098/06, Ley 75/68."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m11_embargos.application.embargo_service import (
    CierreBloqueadoPorAlimentosError,
    EmbargoService,
    TOPE_ALIMENTOS_Y_COOP,
    TOPE_ORDINARIO,
)
from nomina.modules.m11_embargos.domain.embargo import (
    AutoJudicial,
    AutoJudicialIncompletoError,
    CategoriaEmbargo,
    Embargo,
    EstadoEmbargo,
    TransicionEmbargoInvalidaError,
)


_SHA = "a" * 64


def _auto(notif=date(2026, 1, 15)):
    return AutoJudicial(
        numero_proceso="2025-00123",
        despacho="Juzgado 3 Familia Bogotá",
        fecha_auto=date(2026, 1, 10),
        fecha_notificacion=notif,
        oficio_digital_hash=_SHA,
    )


def _embargo(cat, monto=Decimal("0"), cuota=None, activo=True):
    e = Embargo.nuevo(
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        categoria=cat,
        monto_total=monto,
        cuenta_judicial="900-12345",
        auto=_auto(),
        cuota_mensual_fija=cuota,
    )
    if activo:
        e.activar()
    return e


# ---------- Auto Judicial ----------

def test_auto_judicial_requiere_numero_proceso():
    with pytest.raises(AutoJudicialIncompletoError):
        AutoJudicial(
            numero_proceso="",
            despacho="Juzgado X",
            fecha_auto=date.today(),
            fecha_notificacion=None,
            oficio_digital_hash=_SHA,
        )


def test_auto_judicial_requiere_hash_sha256_64_chars():
    with pytest.raises(AutoJudicialIncompletoError):
        AutoJudicial(
            numero_proceso="1",
            despacho="Juzgado",
            fecha_auto=date.today(),
            fecha_notificacion=None,
            oficio_digital_hash="short",
        )


# ---------- Máquina de estados ----------

def test_activar_sin_notificacion_falla():
    e = Embargo.nuevo(
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        categoria=CategoriaEmbargo.ORDINARIO,
        monto_total=Decimal("1000000"),
        cuenta_judicial="x",
        auto=_auto(notif=None),
    )
    with pytest.raises(TransicionEmbargoInvalidaError):
        e.activar()


def test_registrar_pago_pasa_a_cumplido_cuando_se_completa():
    e = _embargo(CategoriaEmbargo.ORDINARIO, monto=Decimal("500000"))
    e.registrar_pago(Decimal("200000"))
    assert e.estado == EstadoEmbargo.ACTIVO
    e.registrar_pago(Decimal("300000"))
    assert e.estado == EstadoEmbargo.CUMPLIDO
    assert e.saldo_pendiente() == Decimal("0")


def test_no_registrar_pago_en_suspendido():
    e = _embargo(CategoriaEmbargo.COOPERATIVAS, monto=Decimal("100000"))
    e.suspender()
    with pytest.raises(TransicionEmbargoInvalidaError):
        e.registrar_pago(Decimal("10000"))


# ---------- Tope alimentos/cooperativas ----------

def test_alimentos_menores_50_pct_salario_total():
    svc = EmbargoService()
    e = _embargo(
        CategoriaEmbargo.ALIMENTOS_MENORES,
        cuota=Decimal("10000000"),  # pide más del tope
    )
    plan = svc.calcular_plan(
        salario=Decimal("2000000"), smlmv=Decimal("1423500"), embargos=[e]
    )
    assert plan.total_descontado == Decimal("1000000")  # 50%
    assert plan.disponible_final == Decimal("1000000")


def test_alimentos_menores_prelacion_sobre_ordinario():
    svc = EmbargoService()
    alim = _embargo(CategoriaEmbargo.ALIMENTOS_MENORES, cuota=Decimal("800000"))
    ord_ = _embargo(CategoriaEmbargo.ORDINARIO, cuota=Decimal("500000"))
    plan = svc.calcular_plan(
        salario=Decimal("3000000"), smlmv=Decimal("1423500"), embargos=[ord_, alim]
    )
    # Debe aparecer alimentos primero
    assert plan.descuentos[0].categoria == CategoriaEmbargo.ALIMENTOS_MENORES
    assert plan.descuentos[0].monto_aplicado == Decimal("800000")


def test_ordinario_20_pct_excedente_sobre_smlmv():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ORDINARIO, cuota=Decimal("5000000"))
    plan = svc.calcular_plan(
        salario=Decimal("3000000"), smlmv=Decimal("1423500"), embargos=[e]
    )
    # Excedente = 1_576_500; 20% = 315_300
    assert plan.total_descontado == Decimal("315300")


def test_ordinario_inembargable_si_salario_igual_smlmv():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ORDINARIO, cuota=Decimal("100000"))
    plan = svc.calcular_plan(
        salario=Decimal("1423500"), smlmv=Decimal("1423500"), embargos=[e]
    )
    assert plan.total_descontado == Decimal("0")
    assert plan.descuentos[0].motivo_tope in ("TOPE_CATEGORIA", "SIN_SALDO")


def test_ordinario_inembargable_sobre_prestaciones():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ORDINARIO, cuota=Decimal("100000"))
    plan = svc.calcular_plan(
        salario=Decimal("3000000"),
        smlmv=Decimal("1423500"),
        embargos=[e],
        es_prestacion=True,
    )
    assert plan.total_descontado == Decimal("0")
    assert plan.descuentos[0].motivo_tope == "INEMBARGABLE_PRESTACION"


def test_alimentos_aplican_sobre_prestaciones_al_50_pct():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ALIMENTOS_MENORES, cuota=Decimal("10000000"))
    plan = svc.calcular_plan(
        salario=Decimal("2000000"),
        smlmv=Decimal("1423500"),
        embargos=[e],
        es_prestacion=True,
    )
    assert plan.total_descontado == Decimal("1000000")


def test_cooperativa_y_alimentos_comparten_tope_50_pct():
    svc = EmbargoService()
    alim = _embargo(CategoriaEmbargo.ALIMENTOS_MENORES, cuota=Decimal("600000"))
    coop = _embargo(CategoriaEmbargo.COOPERATIVAS, cuota=Decimal("700000"))
    plan = svc.calcular_plan(
        salario=Decimal("2000000"), smlmv=Decimal("1423500"), embargos=[alim, coop]
    )
    # Tope 50% = 1_000_000. Alim=600k (primero), coop recibe max 400k
    assert plan.descuentos[0].monto_aplicado == Decimal("600000")
    assert plan.descuentos[1].monto_aplicado == Decimal("400000")
    assert plan.total_descontado == Decimal("1000000")


def test_ordinario_y_alimentos_no_comparten_cubeta():
    """Los topes son independientes: alimentos 50% + ordinario 20% sobre excedente."""
    svc = EmbargoService()
    alim = _embargo(CategoriaEmbargo.ALIMENTOS_MENORES, cuota=Decimal("800000"))
    ord_ = _embargo(CategoriaEmbargo.ORDINARIO, cuota=Decimal("500000"))
    plan = svc.calcular_plan(
        salario=Decimal("3000000"), smlmv=Decimal("1423500"), embargos=[alim, ord_]
    )
    # alim: 800k; ordinario tope = 20% * (3000000 - 1423500) = 315300
    assert plan.descuentos[0].monto_aplicado == Decimal("800000")
    assert plan.descuentos[1].monto_aplicado == Decimal("315300")


def test_monto_total_limita_pago_recurrente():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ORDINARIO, monto=Decimal("100000"), cuota=Decimal("500000"))
    plan = svc.calcular_plan(
        salario=Decimal("3000000"), smlmv=Decimal("1423500"), embargos=[e]
    )
    assert plan.total_descontado == Decimal("100000")


def test_embargo_suspendido_no_se_aplica():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ORDINARIO, cuota=Decimal("100000"))
    e.suspender()
    plan = svc.calcular_plan(
        salario=Decimal("3000000"), smlmv=Decimal("1423500"), embargos=[e]
    )
    assert plan.descuentos == []
    assert plan.total_descontado == Decimal("0")


# ---------- RF-11.3 bloqueo cierre ----------

def test_cierre_bloqueado_si_alimentos_notificados_sin_activar():
    svc = EmbargoService()
    e = Embargo.nuevo(
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        categoria=CategoriaEmbargo.ALIMENTOS_MENORES,
        monto_total=Decimal("0"),
        cuenta_judicial="x",
        auto=_auto(),  # notificado
        cuota_mensual_fija=Decimal("100000"),
    )
    # REGISTRADO pero notificado
    with pytest.raises(CierreBloqueadoPorAlimentosError):
        svc.verificar_cierre_nomina([e])


def test_cierre_ok_si_alimentos_activos():
    svc = EmbargoService()
    e = _embargo(CategoriaEmbargo.ALIMENTOS_MENORES, cuota=Decimal("100000"))
    svc.verificar_cierre_nomina([e])  # no raise


# ---------- Constantes legales ----------

def test_constantes_legales():
    assert TOPE_ALIMENTOS_Y_COOP == Decimal("0.50")
    assert TOPE_ORDINARIO == Decimal("0.20")
