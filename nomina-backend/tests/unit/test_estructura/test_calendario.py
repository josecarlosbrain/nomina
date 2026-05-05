"""Tests — Calendario Institucional."""
from __future__ import annotations
from datetime import date
from uuid import uuid4
import pytest
from nomina.modules.estructura.calendario.domain.entities import (
    AmbitoFestivo, CalendarioFestivo, dias_habiles_entre, es_festivo,
)

def _festivo(fecha, nombre="Test"):
    return CalendarioFestivo(id=uuid4(), tenant_id=uuid4(), fecha=fecha, nombre=nombre, ambito=AmbitoFestivo.NACIONAL, anio=fecha.year)

class TestDiasHabiles:
    def test_semana_sin_festivos(self):
        # Lun 2026-01-05 a Vie 2026-01-09
        assert dias_habiles_entre(date(2026, 1, 5), date(2026, 1, 9), []) == 5

    def test_semana_con_festivo(self):
        festivos = [_festivo(date(2026, 1, 7))]
        assert dias_habiles_entre(date(2026, 1, 5), date(2026, 1, 9), festivos) == 4

    def test_fin_de_semana_no_cuenta(self):
        # Sab 2026-01-10 a Dom 2026-01-11
        assert dias_habiles_entre(date(2026, 1, 10), date(2026, 1, 11), []) == 0

    def test_un_dia_habil(self):
        assert dias_habiles_entre(date(2026, 1, 5), date(2026, 1, 5), []) == 1

    def test_un_dia_festivo(self):
        festivos = [_festivo(date(2026, 1, 5))]
        assert dias_habiles_entre(date(2026, 1, 5), date(2026, 1, 5), festivos) == 0

class TestEsFestivo:
    def test_es_festivo(self):
        festivos = [_festivo(date(2026, 1, 1), "Año Nuevo")]
        assert es_festivo(date(2026, 1, 1), festivos) is True

    def test_no_es_festivo(self):
        festivos = [_festivo(date(2026, 1, 1), "Año Nuevo")]
        assert es_festivo(date(2026, 1, 2), festivos) is False

    def test_festivo_inactivo_no_cuenta(self):
        f = _festivo(date(2026, 1, 1))
        f.activo = False
        assert es_festivo(date(2026, 1, 1), [f]) is False
