"""Tests M29 — Portal Deducciones Tributarias (art. 387/336/126 ET)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m29_deducciones_tributarias.application.deducciones_service import (
    BaseCalculoRetencion,
    DeduccionesTributariasService,
)
from nomina.modules.m29_deducciones_tributarias.domain.deducciones import (
    DeduccionInvalidaError,
    SolicitudDeduccion,
    SoporteDocumental,
    TipoDeduccion,
)


UVT_2026 = Decimal("49799")  # aproximado


def _sop():
    return SoporteDocumental(tipo="PDF", nombre_archivo="s.pdf",
                             hash_sha256="a" * 64, fecha_carga=date.today())


def _sol(tipo, valor, estado=None):
    s = SolicitudDeduccion(
        id=uuid4(), tenant_id=uuid4(), empleado_documento="8",
        anio_gravable=2026, tipo=tipo, valor_mensual=Decimal(str(valor)),
        soportes=[_sop()],
    )
    if estado is not None:
        s.estado = estado
    return s


def test_soporte_hash_invalido():
    with pytest.raises(DeduccionInvalidaError):
        SoporteDocumental("PDF", "x.pdf", "short", date.today())


def test_solicitud_sin_soportes():
    with pytest.raises(DeduccionInvalidaError):
        SolicitudDeduccion(
            id=uuid4(), tenant_id=uuid4(), empleado_documento="8",
            anio_gravable=2026, tipo=TipoDeduccion.DEPENDIENTES,
            valor_mensual=Decimal("100"), soportes=[],
        )


def test_estado_maquina():
    s = _sol(TipoDeduccion.DEPENDIENTES, 100000)
    s.radicar(date.today())
    s.aprobar()
    s.marcar_vigente()
    assert s.estado.value == "VIGENTE"


def test_rechazo_con_motivo():
    s = _sol(TipoDeduccion.DEPENDIENTES, 100000)
    s.radicar(date.today())
    s.rechazar("falta soporte")
    assert s.motivo_rechazo == "falta soporte"


def test_dependientes_tope_10pct():
    svc = DeduccionesTributariasService()
    base = BaseCalculoRetencion(ingreso_bruto_mensual=Decimal("5000000"), uvt_valor=UVT_2026)
    s = _sol(TipoDeduccion.DEPENDIENTES, 900000, estado=None)
    from nomina.modules.m29_deducciones_tributarias.domain.deducciones import EstadoSolicitud
    s.estado = EstadoSolicitud.APROBADA
    r = svc.calcular_aplicables(base, [s])
    # tope1 = 500.000 (10%), tope2 = 32*UVT ≈ 1.593.568
    assert r.dependientes == Decimal("500000")


def test_salud_prepagada_tope_16_uvt():
    from nomina.modules.m29_deducciones_tributarias.domain.deducciones import EstadoSolicitud
    svc = DeduccionesTributariasService()
    base = BaseCalculoRetencion(ingreso_bruto_mensual=Decimal("20000000"), uvt_valor=UVT_2026)
    s = _sol(TipoDeduccion.SALUD_PREPAGADA, 2000000)
    s.estado = EstadoSolicitud.APROBADA
    r = svc.calcular_aplicables(base, [s])
    # tope = 16 * 49799 = 796784
    assert r.salud_prepagada == Decimal("16") * UVT_2026


def test_tope_general_40pct_aplica():
    from nomina.modules.m29_deducciones_tributarias.domain.deducciones import EstadoSolicitud
    svc = DeduccionesTributariasService()
    base = BaseCalculoRetencion(ingreso_bruto_mensual=Decimal("10000000"), uvt_valor=UVT_2026)
    # 40% = 4.000.000 ; pensión voluntaria 6M debe recortarse
    s = _sol(TipoDeduccion.PENSION_VOLUNTARIA, 6000000)
    s.estado = EstadoSolicitud.APROBADA
    r = svc.calcular_aplicables(base, [s])
    assert r.tope_general_aplicado
    assert r.total <= Decimal("4000000")


def test_solicitud_no_aprobada_no_cuenta():
    svc = DeduccionesTributariasService()
    base = BaseCalculoRetencion(ingreso_bruto_mensual=Decimal("5000000"), uvt_valor=UVT_2026)
    s = _sol(TipoDeduccion.DEPENDIENTES, 400000)  # BORRADOR
    r = svc.calcular_aplicables(base, [s])
    assert r.dependientes == Decimal("0")
    assert r.total == Decimal("0")
