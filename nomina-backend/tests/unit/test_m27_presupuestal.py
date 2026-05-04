"""Tests M27 — CDP/RP Presupuestal."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m27_presupuestal.application.presupuestal_service import (
    PresupuestalService,
    SolicitudCDPNomina,
)
from nomina.modules.m27_presupuestal.domain.presupuestal import (
    EstadoCDP,
    EstadoRP,
    PresupuestalError,
    RubroPresupuestal,
    SaldoInsuficienteError,
)


def _svc_con_rubro(ap=Decimal("100000000")):
    svc = PresupuestalService()
    svc.registrar_rubro(
        RubroPresupuestal(
            codigo="2.1.1.01.01",
            nombre="Sueldos personal nómina",
            apropiacion_inicial=ap,
        )
    )
    return svc


def test_rubro_disponible_inicial():
    r = RubroPresupuestal("X", "X", Decimal("1000"))
    assert r.disponible == Decimal("1000")
    r.adiciones = Decimal("500")
    assert r.apropiacion_vigente == Decimal("1500")


def test_comprometer_excede_disponible():
    r = RubroPresupuestal("X", "X", Decimal("100"))
    with pytest.raises(SaldoInsuficienteError):
        r.comprometer(Decimal("200"))


def test_cdp_valor_cero_rechazado():
    with pytest.raises(PresupuestalError):
        from nomina.modules.m27_presupuestal.domain.presupuestal import CDP
        CDP(id=uuid4(), tenant_id=uuid4(), numero="C1", vigencia=2026,
            rubro_codigo="X", valor=Decimal("0"), fecha=date.today(), objeto="x")


def test_expedir_cdp_ok():
    svc = _svc_con_rubro()
    sol = SolicitudCDPNomina(
        tenant_id=uuid4(), vigencia=2026, rubro_codigo="2.1.1.01.01",
        valor_estimado=Decimal("20000000"), periodo_nomina="2026-02",
        fecha=date(2026, 2, 1),
    )
    cdp = svc.expedir_cdp(sol, "Nómina febrero 2026")
    assert cdp.estado == EstadoCDP.EXPEDIDO
    assert cdp.numero.startswith("CDP-2026-")


def test_expedir_cdp_sin_disponible():
    svc = _svc_con_rubro(ap=Decimal("1000"))
    sol = SolicitudCDPNomina(
        tenant_id=uuid4(), vigencia=2026, rubro_codigo="2.1.1.01.01",
        valor_estimado=Decimal("2000"), periodo_nomina="2026-02",
        fecha=date(2026, 2, 1),
    )
    with pytest.raises(SaldoInsuficienteError):
        svc.expedir_cdp(sol, "x")


def test_expedir_rp_compromete_rubro_y_cdp():
    svc = _svc_con_rubro()
    sol = SolicitudCDPNomina(
        tenant_id=uuid4(), vigencia=2026, rubro_codigo="2.1.1.01.01",
        valor_estimado=Decimal("5000000"), periodo_nomina="2026-02",
        fecha=date(2026, 2, 1),
    )
    cdp = svc.expedir_cdp(sol, "x")
    rp = svc.expedir_rp(cdp.id, "900123456", Decimal("5000000"), date(2026, 2, 5), "x")
    assert rp.estado == EstadoRP.EXPEDIDO
    assert svc.get_rubro("2.1.1.01.01").comprometido == Decimal("5000000")
    assert svc.get_rubro("2.1.1.01.01").disponible == Decimal("95000000")


def test_rp_flujo_obligar_pagar():
    svc = _svc_con_rubro()
    cdp = svc.expedir_cdp(
        SolicitudCDPNomina(uuid4(), 2026, "2.1.1.01.01", Decimal("1000000"),
                           "2026-02", date(2026, 2, 1)),
        "x",
    )
    rp = svc.expedir_rp(cdp.id, "T", Decimal("1000000"), date(2026, 2, 5), "x")
    svc.obligar_rp(rp.id, Decimal("1000000"))
    assert rp.estado == EstadoRP.OBLIGADO
    svc.pagar_rp(rp.id, Decimal("1000000"))
    assert rp.estado == EstadoRP.PAGADO
    r = svc.get_rubro("2.1.1.01.01")
    assert r.comprometido == Decimal("1000000")
    assert r.obligado == Decimal("1000000")
    assert r.pagado == Decimal("1000000")


def test_rp_pago_sin_obligar_falla():
    svc = _svc_con_rubro()
    cdp = svc.expedir_cdp(
        SolicitudCDPNomina(uuid4(), 2026, "2.1.1.01.01", Decimal("100"),
                           "p", date(2026, 2, 1)),
        "x",
    )
    rp = svc.expedir_rp(cdp.id, "T", Decimal("100"), date.today(), "x")
    with pytest.raises(PresupuestalError):
        svc.pagar_rp(rp.id, Decimal("100"))


def test_ejecucion_pct():
    svc = _svc_con_rubro(ap=Decimal("1000000"))
    cdp = svc.expedir_cdp(
        SolicitudCDPNomina(uuid4(), 2026, "2.1.1.01.01", Decimal("250000"),
                           "p", date(2026, 2, 1)),
        "x",
    )
    svc.expedir_rp(cdp.id, "T", Decimal("250000"), date.today(), "x")
    ej = svc.ejecucion_rubro("2.1.1.01.01")
    assert ej.comprometido == Decimal("250000")
    assert ej.pct_ejecucion == Decimal("25")


def test_verificar_disponibilidad_liquidacion():
    svc = _svc_con_rubro(ap=Decimal("1000"))
    assert svc.verificar_disponibilidad_liquidacion("2.1.1.01.01", Decimal("500"))
    assert not svc.verificar_disponibilidad_liquidacion("2.1.1.01.01", Decimal("2000"))


def test_anular_cdp_con_compromisos_falla():
    svc = _svc_con_rubro()
    cdp = svc.expedir_cdp(
        SolicitudCDPNomina(uuid4(), 2026, "2.1.1.01.01", Decimal("100"),
                           "p", date(2026, 2, 1)),
        "x",
    )
    svc.expedir_rp(cdp.id, "T", Decimal("100"), date.today(), "x")
    with pytest.raises(PresupuestalError):
        cdp.anular()
