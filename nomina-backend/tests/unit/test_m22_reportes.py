"""Tests M22 — Reportes consolidados."""
from __future__ import annotations

from decimal import Decimal

from nomina.modules.m22_reportes.application.reportes_service import ReportesService


def test_reporte_nomina_mensual_csv():
    svc = ReportesService()
    liqs = [
        {"empleado_documento": "1", "empleado_nombre": "Ana", "cargo": "Auxiliar",
         "total_devengado": "2000000", "total_deducido": "200000", "neto": "1800000"},
        {"empleado_documento": "2", "empleado_nombre": "Luis", "cargo": "Prof",
         "total_devengado": "3000000", "total_deducido": "300000", "neto": "2700000"},
    ]
    csv_out = svc.reporte_nomina_mensual("2026-02", liqs)
    assert "empleado_documento" in csv_out
    assert "Ana" in csv_out and "Luis" in csv_out
    assert csv_out.count("\n") >= 3  # header + 2 filas


def test_totales_periodo():
    svc = ReportesService()
    liqs = [
        {"total_devengado": 1000, "total_deducido": 100, "neto": 900},
        {"total_devengado": 2000, "total_deducido": 200, "neto": 1800},
    ]
    t = svc.totales_periodo(liqs)
    assert t["empleados"] == 2
    assert t["total_devengado"] == Decimal("3000")
    assert t["total_neto"] == Decimal("2700")


def test_reporte_pagos_terceros():
    svc = ReportesService()
    pagos = [{"nit_tercero": "900", "nombre": "EPS", "concepto": "salud",
              "valor": "500000", "periodo": "2026-02"}]
    out = svc.reporte_pagos_terceros(pagos)
    assert "EPS" in out
    assert "500000" in out


def test_reporte_parafiscales_cabecera():
    svc = ReportesService()
    out = svc.reporte_parafiscales([])
    assert out.strip() == "operador,tipo,ibc,porcentaje,valor"


def test_reporte_presupuestal():
    svc = ReportesService()
    rubros = [{"codigo": "2.1.1.01.01", "nombre": "Sueldos",
               "apropiacion_vigente": "100000000", "comprometido": "20000000",
               "obligado": "20000000", "pagado": "15000000",
               "disponible": "80000000", "pct_ejecucion": "20"}]
    out = svc.reporte_presupuestal(rubros)
    assert "Sueldos" in out
    assert "20" in out


def test_reporte_retenciones():
    svc = ReportesService()
    rets = [{"empleado_documento": "1", "empleado_nombre": "Ana",
             "base_gravable": "3000000", "uvt_base": "60",
             "retencion_mes": "50000", "retencion_acumulada": "100000"}]
    out = svc.reporte_retenciones(rets)
    assert "Ana" in out
    assert "base_gravable" in out


def test_reporte_historico_empleado():
    svc = ReportesService()
    out = svc.reporte_historico_empleado("1", [
        {"periodo": "2026-01", "total_devengado": 2000000, "total_deducido": 200000,
         "neto": 1800000, "novedades": ""},
    ])
    assert "2026-01" in out
