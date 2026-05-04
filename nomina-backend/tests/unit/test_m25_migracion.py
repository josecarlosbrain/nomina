"""Tests M25 — Migración Nóminas Históricas."""
from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m25_migracion.application.migracion_service import MigracionService
from nomina.modules.m25_migracion.domain.migracion import (
    EstadoMigracion,
    MigracionError,
)

HEADER = "periodo,empleado_documento,empleado_nombre,total_devengado,total_deducido,neto,concepto_json\n"


def test_cargar_csv_basico():
    svc = MigracionService()
    csv_body = HEADER + "2025-01,111,Ana,2000000,200000,1800000,{}\n"
    lote = svc.cargar_csv(uuid4(), "hist.csv", csv_body)
    assert len(lote.filas) == 1
    assert lote.estado == EstadoMigracion.CARGADA
    assert len(lote.archivo_hash) == 64


def test_cargar_csv_sin_columnas_falla():
    svc = MigracionService()
    with pytest.raises(MigracionError):
        svc.cargar_csv(uuid4(), "x.csv", "a,b,c\n1,2,3\n")


def test_validar_cuadratura_correcta():
    svc = MigracionService()
    csv_body = HEADER + "2025-01,111,Ana,2000000,200000,1800000,{}\n"
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    svc.validar(lote)
    assert lote.estado == EstadoMigracion.VALIDADA
    assert lote.errores == []


def test_validar_cuadratura_incorrecta():
    svc = MigracionService()
    csv_body = HEADER + "2025-01,111,Ana,2000000,200000,1700000,{}\n"
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    svc.validar(lote)
    assert lote.estado == EstadoMigracion.RECHAZADA
    assert any(e.codigo == "CUADRE" for e in lote.errores)


def test_validar_duplicados():
    svc = MigracionService()
    csv_body = (
        HEADER
        + "2025-01,111,Ana,1000,100,900,{}\n"
        + "2025-01,111,Ana,1000,100,900,{}\n"
    )
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    svc.validar(lote)
    assert any(e.codigo == "DUPLICADO" for e in lote.errores)


def test_validar_periodo_invalido():
    svc = MigracionService()
    csv_body = HEADER + "2025/01,111,Ana,1000,100,900,{}\n"
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    svc.validar(lote)
    assert any(e.codigo == "PERIODO" for e in lote.errores)


def test_totales():
    svc = MigracionService()
    csv_body = (
        HEADER
        + "2025-01,1,A,1000,100,900,{}\n"
        + "2025-02,2,B,2000,200,1800,{}\n"
    )
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    assert lote.total_devengado() == Decimal("3000")
    assert lote.total_deducido() == Decimal("300")
    assert lote.total_neto() == Decimal("2700")


def test_aplicar_solo_validada():
    svc = MigracionService()
    csv_body = HEADER + "2025-01,1,A,1000,100,900,{}\n"
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    with pytest.raises(MigracionError):
        svc.aplicar(lote)
    svc.validar(lote)
    svc.aplicar(lote)
    assert lote.estado == EstadoMigracion.APLICADA


def test_parse_error_no_rompe_carga():
    svc = MigracionService()
    csv_body = (
        HEADER
        + "2025-01,1,A,NO_NUM,100,900,{}\n"
        + "2025-01,2,B,1000,100,900,{}\n"
    )
    lote = svc.cargar_csv(uuid4(), "h.csv", csv_body)
    assert len(lote.filas) == 1
    assert any(e.codigo == "PARSE" for e in lote.errores)
