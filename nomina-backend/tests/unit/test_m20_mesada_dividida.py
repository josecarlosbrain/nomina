"""Tests M20 — Mesada Pensional Dividida."""
from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m20_mesada_dividida.application.mesada_service import MesadaService
from nomina.modules.m20_mesada_dividida.domain.mesada import (
    Beneficiario,
    MesadaInvalidaError,
    TipoBeneficiario,
    TipoMesada,
)


def test_compartida_empleador_fondo():
    svc = MesadaService()
    p = svc.dividir_compartida(
        tenant_id=uuid4(), periodo="2026-02",
        titular_doc="1", titular_nombre="Titular",
        valor_total=Decimal("2000000"),
        pct_empleador=Decimal("0.30"),
    )
    assert p.tipo == TipoMesada.COMPARTIDA
    assert len(p.cuotas) == 2
    emp = next(c for c in p.cuotas if c.parte == "EMPLEADOR")
    fondo = next(c for c in p.cuotas if c.parte == "FONDO")
    assert emp.valor == Decimal("600000")
    assert fondo.valor == Decimal("1400000")
    assert p.suma_cuotas() == Decimal("2000000")


def test_compartida_pct_invalido():
    svc = MesadaService()
    with pytest.raises(MesadaInvalidaError):
        svc.dividir_compartida(uuid4(), "2026-02", "1", "T",
                               Decimal("100"), Decimal("1.5"))


def test_sustitucion_conyuge_mas_hijos_50_50():
    svc = MesadaService()
    b = [
        Beneficiario("C1", "Esposa", TipoBeneficiario.CONYUGE, Decimal("0.5")),
        Beneficiario("H1", "Hijo1", TipoBeneficiario.HIJO_MENOR, Decimal("0.25")),
        Beneficiario("H2", "Hijo2", TipoBeneficiario.HIJO_MENOR, Decimal("0.25")),
    ]
    p = svc.dividir_sustitucion(uuid4(), "2026-02", Decimal("1000000"), b)
    assert p.tipo == TipoMesada.SUSTITUCION
    c_esposa = next(c for c in p.cuotas if c.beneficiario_documento == "C1")
    assert c_esposa.valor == Decimal("500000")
    hijos = [c for c in p.cuotas if c.beneficiario_documento.startswith("H")]
    assert sum((c.valor for c in hijos), start=Decimal("0")) == Decimal("500000")
    assert p.suma_cuotas() == Decimal("1000000")


def test_sustitucion_solo_hijos():
    svc = MesadaService()
    b = [
        Beneficiario("H1", "a", TipoBeneficiario.HIJO_MENOR, Decimal("0.5")),
        Beneficiario("H2", "b", TipoBeneficiario.HIJO_ESTUDIANTE, Decimal("0.5")),
    ]
    p = svc.dividir_sustitucion(uuid4(), "2026-02", Decimal("900000"), b)
    assert all(c.valor == Decimal("450000") for c in p.cuotas)


def test_sustitucion_solo_conyuge():
    svc = MesadaService()
    b = [Beneficiario("C", "E", TipoBeneficiario.CONYUGE, Decimal("1"))]
    p = svc.dividir_sustitucion(uuid4(), "2026-02", Decimal("777777"), b)
    assert p.cuotas[0].valor == Decimal("777777")


def test_sustitucion_padres_cuando_no_conyuge_ni_hijos():
    svc = MesadaService()
    b = [
        Beneficiario("P1", "Padre", TipoBeneficiario.PADRES, Decimal("0.5")),
        Beneficiario("P2", "Madre", TipoBeneficiario.PADRES, Decimal("0.5")),
    ]
    p = svc.dividir_sustitucion(uuid4(), "2026-02", Decimal("800000"), b)
    assert all(c.valor == Decimal("400000") for c in p.cuotas)


def test_sustitucion_sin_beneficiarios_falla():
    svc = MesadaService()
    with pytest.raises(MesadaInvalidaError):
        svc.dividir_sustitucion(uuid4(), "2026-02", Decimal("100"), [])


def test_sustitucion_redondeo_absorbido():
    svc = MesadaService()
    # 1000 / 3 = 333.33... → ajuste final
    b = [
        Beneficiario(f"H{i}", f"x{i}", TipoBeneficiario.HIJO_MENOR, Decimal("0.33"))
        for i in range(3)
    ]
    p = svc.dividir_sustitucion(uuid4(), "2026-02", Decimal("1000"), b)
    assert p.suma_cuotas() == Decimal("1000")
