"""Tests M21 — historial salarios + retroactivos."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m21_aumentos.application.retroactivo_service import (
    RetroactivoService,
)
from nomina.modules.m21_aumentos.domain.historico_salario import (
    HistorialInmutableError,
    HistorialSalario,
    RegistroHistorialSalario,
    SalarioBajoSMLMVError,
    TipoAumento,
)


def _reg(desde, ab, hasta=None, tipo=TipoAumento.DECRETO_ANUAL):
    return RegistroHistorialSalario(
        id=uuid4(),
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        asignacion_basica=Decimal(str(ab)),
        vigencia_desde=desde,
        vigencia_hasta=hasta,
        tipo_cambio=tipo,
        documento_soporte="Decreto 611/2025",
        usuario_registro_id=uuid4(),
    )


# --- Historial ---

def test_salario_en_fecha_devuelve_vigente():
    h = HistorialSalario(vinculacion_id=uuid4())
    h.agregar(_reg(date(2025, 1, 1), 2000000, hasta=date(2025, 12, 31)))
    h.agregar(_reg(date(2026, 1, 1), 2200000))
    assert h.salario_en(date(2025, 6, 1)) == Decimal("2000000")
    assert h.salario_en(date(2026, 3, 1)) == Decimal("2200000")


def test_registro_cerrado_es_inmutable():
    r = _reg(date(2025, 1, 1), 2000000)
    r.cerrar()
    with pytest.raises(HistorialInmutableError):
        r.modificar_asignacion(Decimal("2500000"))


def test_alerta_salario_bajo_smlmv():
    h = HistorialSalario(vinculacion_id=uuid4())
    h.agregar(_reg(date(2026, 1, 1), 1200000))
    with pytest.raises(SalarioBajoSMLMVError):
        h.verificar_sobre_smlmv(Decimal("1423500"), date(2026, 3, 1))


def test_salario_no_bajo_smlmv_no_alerta():
    h = HistorialSalario(vinculacion_id=uuid4())
    h.agregar(_reg(date(2026, 1, 1), 1500000))
    h.verificar_sobre_smlmv(Decimal("1423500"), date(2026, 3, 1))


def test_sin_registro_vigente_falla():
    h = HistorialSalario(vinculacion_id=uuid4())
    h.agregar(_reg(date(2026, 1, 1), 1500000))
    with pytest.raises(ValueError):
        h.salario_en(date(2024, 12, 1))


# --- Retroactivo ---

def test_retroactivo_calcula_diferencia_mensual():
    svc = RetroactivoService()
    res = svc.calcular(
        vinculacion_id=uuid4(),
        salario_anterior=Decimal("2000000"),
        salario_nuevo=Decimal("2200000"),
        fecha_vigencia=date(2026, 1, 1),
        fecha_decreto=date(2026, 4, 15),
        fecha_hasta=date(2026, 3, 31),
    )
    # 3 meses × 200k = 600k
    assert len(res.periodos) == 3
    assert res.total_retroactivo == Decimal("600000")


def test_retroactivo_primer_mes_parcial():
    svc = RetroactivoService()
    res = svc.calcular(
        vinculacion_id=uuid4(),
        salario_anterior=Decimal("1500000"),
        salario_nuevo=Decimal("1800000"),
        fecha_vigencia=date(2026, 1, 16),  # desde día 16
        fecha_decreto=date(2026, 3, 1),
        fecha_hasta=date(2026, 2, 28),
    )
    # primer mes: 30-16+1 = 15 días → 300000/30*15 = 150000
    # feb: 30 días → 300000
    assert res.periodos[0].dias_laborados == 15
    assert res.periodos[0].diferencia == Decimal("150000")
    assert res.periodos[1].diferencia == Decimal("300000")


def test_retroactivo_genera_planilla_n_por_periodo():
    svc = RetroactivoService()
    res = svc.calcular(
        vinculacion_id=uuid4(),
        salario_anterior=Decimal("2000000"),
        salario_nuevo=Decimal("2200000"),
        fecha_vigencia=date(2026, 1, 1),
        fecha_decreto=date(2026, 4, 15),
        fecha_hasta=date(2026, 3, 31),
    )
    assert len(res.planillas_n) == 3
    assert all(p["tipo"] == "N" for p in res.planillas_n)
    assert res.planillas_n[0]["periodo"] == "2026-01"


def test_retroactivo_impacto_cesantias():
    svc = RetroactivoService()
    res = svc.calcular(
        vinculacion_id=uuid4(),
        salario_anterior=Decimal("2000000"),
        salario_nuevo=Decimal("2400000"),
        fecha_vigencia=date(2026, 1, 1),
        fecha_decreto=date(2026, 4, 15),
        fecha_hasta=date(2026, 12, 31),
    )
    # 12 meses × 400k = 4_800_000; cesantías ≈ 400_000
    assert res.total_retroactivo == Decimal("4800000")
    assert res.impacto_cesantias == Decimal("400000")


def test_retroactivo_nuevo_menor_falla():
    svc = RetroactivoService()
    with pytest.raises(ValueError):
        svc.calcular(
            vinculacion_id=uuid4(),
            salario_anterior=Decimal("2000000"),
            salario_nuevo=Decimal("1900000"),
            fecha_vigencia=date(2026, 1, 1),
            fecha_decreto=date(2026, 4, 15),
            fecha_hasta=date(2026, 3, 31),
        )
