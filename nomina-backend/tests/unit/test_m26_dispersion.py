"""Tests M26 — Dispersión bancaria."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m26_dispersion.application.dispersion_service import (
    DispersionService,
    EmpleadoPago,
)
from nomina.modules.m26_dispersion.domain.dispersion import (
    DispersionInvalidaError,
    EstadoDispersion,
    FormatoBanco,
    LineaDispersion,
    TipoCuenta,
)


def _emp(doc, neto, banco="007", cuenta="12345"):
    return EmpleadoPago(
        documento=doc,
        nombre=f"Emp {doc}",
        banco_destino=banco,
        tipo_cuenta=TipoCuenta.AHORROS,
        numero_cuenta=cuenta,
        neto=Decimal(str(neto)),
    )


def test_linea_valor_cero_rechazada():
    with pytest.raises(DispersionInvalidaError):
        LineaDispersion(
            empleado_documento="1", empleado_nombre="X",
            tipo_cuenta=TipoCuenta.AHORROS, numero_cuenta="1",
            banco_destino_codigo="007", valor=Decimal("0"), referencia="N-01",
        )


def test_linea_sin_cuenta_rechazada():
    with pytest.raises(DispersionInvalidaError):
        LineaDispersion(
            empleado_documento="1", empleado_nombre="X",
            tipo_cuenta=TipoCuenta.AHORROS, numero_cuenta="",
            banco_destino_codigo="007", valor=Decimal("100"), referencia="N-01",
        )


def test_generar_archivo_excluye_sin_cuenta_y_reporta():
    svc = DispersionService()
    emps = [
        _emp("111", 2000000),
        _emp("222", 1500000, cuenta=""),   # sin cuenta
        _emp("333", 1800000, banco=""),    # sin banco
        _emp("444", 0),                    # neto 0 excluido
        _emp("555", 1900000),
    ]
    arch, rep = svc.generar_archivo_empleados(
        tenant_id=uuid4(),
        periodo_id=uuid4(),
        empleados=emps,
        formato=FormatoBanco.ACH_GENERICO,
        banco_pagador="007",
        fecha_pago=date(2026, 2, 5),
        numero_nomina="N-2026-01",
    )
    assert len(arch.lineas) == 2
    assert arch.total == Decimal("3900000")
    assert rep.empleados_sin_cuenta == ["222"]
    assert rep.empleados_sin_banco == ["333"]


def test_total_archivo_igual_suma_netos():
    svc = DispersionService()
    arch, _ = svc.generar_archivo_empleados(
        tenant_id=uuid4(),
        periodo_id=uuid4(),
        empleados=[_emp("1", 1000000), _emp("2", 2000000)],
        formato=FormatoBanco.ACH_GENERICO,
        banco_pagador="007",
        fecha_pago=date(2026, 2, 5),
        numero_nomina="N-2026-01",
    )
    assert arch.total == Decimal("3000000")


def test_txt_ancho_fijo_layout_correcto():
    svc = DispersionService()
    arch, _ = svc.generar_archivo_empleados(
        tenant_id=uuid4(), periodo_id=uuid4(),
        empleados=[_emp("12345", 1000000)],
        formato=FormatoBanco.ACH_GENERICO, banco_pagador="007",
        fecha_pago=date(2026, 2, 5), numero_nomina="N-01",
    )
    txt = svc.serializar_txt_ancho_fijo(arch)
    linea = txt.split("\n")[0]
    # 15 + 40 + 1 + 20 + 3 + 15 + 20 = 114
    assert len(linea) == 114
    assert linea.startswith("12345          ")
    assert "000000001000000" in linea  # valor padded


def test_pain001_iso20022():
    svc = DispersionService()
    arch, _ = svc.generar_archivo_empleados(
        tenant_id=uuid4(), periodo_id=uuid4(),
        empleados=[_emp("1", 500000), _emp("2", 750000)],
        formato=FormatoBanco.PAIN001_ISO20022, banco_pagador="007",
        fecha_pago=date(2026, 2, 5), numero_nomina="N-01",
    )
    xml = svc.serializar_pain001(arch)
    assert "pain.001.001.09" in xml
    assert "<NbOfTxs>2</NbOfTxs>" in xml
    assert "<CtrlSum>1250000</CtrlSum>" in xml
    assert xml.count("<CdtTrfTxInf>") == 2


def test_estados_enviado_confirmado():
    svc = DispersionService()
    arch, _ = svc.generar_archivo_empleados(
        tenant_id=uuid4(), periodo_id=uuid4(),
        empleados=[_emp("1", 100000)],
        formato=FormatoBanco.ACH_GENERICO, banco_pagador="007",
        fecha_pago=date(2026, 2, 5), numero_nomina="N",
    )
    assert arch.estado == EstadoDispersion.GENERADO
    arch.marcar_enviado()
    assert arch.estado == EstadoDispersion.ENVIADO_BANCO
    arch.confirmar()
    assert arch.estado == EstadoDispersion.CONFIRMADO


def test_rechazo_parcial():
    svc = DispersionService()
    arch, _ = svc.generar_archivo_empleados(
        tenant_id=uuid4(), periodo_id=uuid4(),
        empleados=[_emp("1", 100000)],
        formato=FormatoBanco.ACH_GENERICO, banco_pagador="007",
        fecha_pago=date(2026, 2, 5), numero_nomina="N",
    )
    arch.marcar_enviado()
    arch.registrar_rechazo("1", "cuenta inexistente")
    assert arch.estado == EstadoDispersion.RECHAZADO_PARCIAL
    assert len(arch.rechazos) == 1


def test_pagos_operadoras_agrupa_y_suma():
    svc = DispersionService()
    lib = {
        "RUNEOL001": [
            {"monto": Decimal("200000"), "operadora": "Coop A", "cuenta_bancaria": "900-1"},
            {"monto": Decimal("150000"), "operadora": "Coop A", "cuenta_bancaria": "900-1"},
        ],
        "RUNEOL002": [
            {"monto": Decimal("300000"), "operadora": "Coop B", "cuenta_bancaria": "900-2"},
        ],
    }
    pagos = svc.generar_pagos_operadoras(lib)
    assert len(pagos) == 2
    pa = next(p for p in pagos if p.nit == "RUNEOL001")
    assert pa.monto == Decimal("350000")


def test_pagos_embargos_genera_comprobantes():
    svc = DispersionService()
    desc = [
        {
            "monto": Decimal("400000"),
            "cuenta_judicial": "900-JUZ",
            "numero_proceso": "2025-123",
            "despacho": "Juzgado 3 Familia",
        }
    ]
    pagos = svc.generar_pagos_embargos(desc)
    assert len(pagos) == 1
    assert pagos[0].concepto == "Embargo proceso 2025-123"


def test_pagos_operadoras_excluye_total_cero():
    svc = DispersionService()
    lib = {"R1": [{"monto": Decimal("0"), "operadora": "X"}]}
    assert svc.generar_pagos_operadoras(lib) == []
