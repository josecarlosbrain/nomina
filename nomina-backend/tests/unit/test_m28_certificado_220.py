"""Tests M28 — Certificado F220."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m28_certificado_220.application.certificado_service import (
    AportesAnuales,
    Certificado220Service,
    LineaPagoAnual,
)
from nomina.modules.m28_certificado_220.domain.certificado import (
    Certificado220Error,
    Empleador220,
    ExpedicionFueraDePlazoError,
    Trabajador220,
)


def _empl():
    return Empleador220(nit="900123456", dv="7", razon_social="MUNICIPIO X",
                        direccion="Calle 1", ciudad_codigo="11001")


def _trab():
    return Trabajador220(documento="8888", tipo_documento="CC", nombre="Ana",
                         direccion="Cra 2", ciudad_codigo="11001")


def test_consolidar_totales():
    svc = Certificado220Service()
    cert = svc.consolidar(
        tenant_id=uuid4(), anio_gravable=2025,
        empleador=_empl(), trabajador=_trab(),
        pagos=[
            LineaPagoAnual("salario", Decimal("24000000")),
            LineaPagoAnual("prestacion", Decimal("4000000")),
            LineaPagoAnual("cesantia_interes", Decimal("300000")),
        ],
        aportes=AportesAnuales(
            salud_obligatoria=Decimal("960000"),
            pension_obligatoria=Decimal("960000"),
        ),
        retencion_practicada=Decimal("500000"),
        fecha_expedicion=date(2026, 3, 15),
    )
    assert cert.pagos_salarios == Decimal("24000000")
    assert cert.pagos_prestaciones_sociales == Decimal("4000000")
    assert cert.cesantias_intereses_pagados == Decimal("300000")
    assert cert.total_ingresos_brutos() == Decimal("28300000")
    assert cert.total_aportes_y_exentos() == Decimal("1920000")
    assert cert.valor_retencion_practicada == Decimal("500000")


def test_expedicion_fuera_de_plazo():
    svc = Certificado220Service()
    with pytest.raises(ExpedicionFueraDePlazoError):
        svc.consolidar(
            tenant_id=uuid4(), anio_gravable=2025,
            empleador=_empl(), trabajador=_trab(),
            pagos=[LineaPagoAnual("salario", Decimal("1"))],
            aportes=AportesAnuales(Decimal("0"), Decimal("0")),
            retencion_practicada=Decimal("0"),
            fecha_expedicion=date(2026, 4, 1),
        )


def test_concepto_desconocido():
    svc = Certificado220Service()
    with pytest.raises(Certificado220Error):
        svc.consolidar(
            tenant_id=uuid4(), anio_gravable=2025,
            empleador=_empl(), trabajador=_trab(),
            pagos=[LineaPagoAnual("raro", Decimal("1"))],
            aportes=AportesAnuales(Decimal("0"), Decimal("0")),
            retencion_practicada=Decimal("0"),
            fecha_expedicion=date(2026, 3, 1),
        )


def test_serializar_texto_contiene_campos_clave():
    svc = Certificado220Service()
    cert = svc.consolidar(
        tenant_id=uuid4(), anio_gravable=2025,
        empleador=_empl(), trabajador=_trab(),
        pagos=[LineaPagoAnual("salario", Decimal("1000"))],
        aportes=AportesAnuales(Decimal("40"), Decimal("40")),
        retencion_practicada=Decimal("50"),
        fecha_expedicion=date(2026, 3, 1),
    )
    txt = svc.serializar_texto(cert)
    assert "FORMULARIO 220" in txt
    assert "2025" in txt
    assert "NIT 900123456-7" in txt
    assert "Ana" in txt
    assert "TOTAL INGRESOS BRUTOS: 1000" in txt


def test_multiples_lineas_mismo_concepto_suman():
    svc = Certificado220Service()
    cert = svc.consolidar(
        tenant_id=uuid4(), anio_gravable=2025,
        empleador=_empl(), trabajador=_trab(),
        pagos=[
            LineaPagoAnual("salario", Decimal("1000")),
            LineaPagoAnual("salario", Decimal("2000")),
            LineaPagoAnual("salario", Decimal("3000")),
        ],
        aportes=AportesAnuales(Decimal("0"), Decimal("0")),
        retencion_practicada=Decimal("0"),
        fecha_expedicion=date(2026, 3, 1),
    )
    assert cert.pagos_salarios == Decimal("6000")
