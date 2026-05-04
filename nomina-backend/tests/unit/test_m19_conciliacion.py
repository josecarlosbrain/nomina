"""Tests M19 — Conciliación Parafiscales."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m19_conciliacion.application.conciliacion_service import (
    ConciliacionService,
)
from nomina.modules.m19_conciliacion.domain.conciliacion import (
    ConciliacionError,
    EstadoConciliacion,
    SaldoLiquidado,
    TipoOperador,
)


def _saldo(op="SURA", tipo=TipoOperador.SALUD, n=100000, p=100000, e=100000):
    return SaldoLiquidado(
        operador=op, tipo=tipo,
        valor_nomina=Decimal(str(n)),
        valor_pila=Decimal(str(p)),
        valor_extracto=Decimal(str(e)),
    )


def test_conciliacion_cuadrada():
    svc = ConciliacionService()
    c = svc.iniciar(uuid4(), uuid4(), date(2026, 2, 28))
    svc.conciliar_saldos(c, [_saldo(), _saldo(op="Colpensiones", tipo=TipoOperador.PENSION)])
    assert c.estado == EstadoConciliacion.CUADRADA
    assert c.partidas == []


def test_conciliacion_con_diferencias_nomina_vs_pila():
    svc = ConciliacionService()
    c = svc.iniciar(uuid4(), uuid4(), date(2026, 2, 28))
    svc.conciliar_saldos(c, [_saldo(n=100000, p=95000, e=95000)])
    assert c.estado == EstadoConciliacion.CON_DIFERENCIAS
    assert len(c.partidas) == 1
    assert c.partidas[0].origen == "NOMINA_VS_PILA"
    assert c.partidas[0].valor == Decimal("5000")


def test_tolerancia_redondeo_ignora_diferencias_pequenas():
    svc = ConciliacionService()
    c = svc.iniciar(uuid4(), uuid4(), date(2026, 2, 28))
    svc.conciliar_saldos(c, [_saldo(n=100000, p=99950, e=99950)])
    assert c.estado == EstadoConciliacion.CUADRADA


def test_cerrar_sin_resolver_falla():
    svc = ConciliacionService()
    c = svc.iniciar(uuid4(), uuid4(), date(2026, 2, 28))
    svc.conciliar_saldos(c, [_saldo(n=100000, p=90000)])
    with pytest.raises(ConciliacionError):
        c.cerrar()


def test_cerrar_ok_tras_resolver_todo():
    svc = ConciliacionService()
    c = svc.iniciar(uuid4(), uuid4(), date(2026, 2, 28))
    svc.conciliar_saldos(c, [_saldo(n=100000, p=90000, e=90000)])
    for p in list(c.partidas):
        svc.resolver_partida(c, p.id)
    c.cerrar()
    assert c.estado == EstadoConciliacion.CERRADA


def test_total_diferencias():
    svc = ConciliacionService()
    c = svc.iniciar(uuid4(), uuid4(), date(2026, 2, 28))
    svc.conciliar_saldos(c, [
        _saldo("A", n=100000, p=90000, e=90000),   # dif 10000 NvP
        _saldo("B", n=50000, p=50000, e=45000),    # dif 5000 PvE
    ])
    assert svc.total_diferencias(c) == Decimal("15000")
