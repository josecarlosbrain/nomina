"""Tests — Manuales de Funciones domain entities."""
from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest

from nomina.modules.evaluacion.manuales.domain.entities import (
    ActoAdministrativo, CampoModificado, CompetenciaCargo, DiffManual,
    FuncionCargo, ManualFunciones, NivelDominioRequerido,
    comparar_manuales,
)


def _manual(**kw):
    defaults = dict(
        id=uuid4(), tenant_id=uuid4(), cargo_id=uuid4(),
        version=1, proposito="Dirigir y coordinar las actividades",
    )
    defaults.update(kw)
    return ManualFunciones(**defaults)


class TestManualFunciones:
    def test_crear_borrador(self):
        m = _manual()
        assert m.es_borrador is True
        assert m.vigencia_desde is None

    def test_publicar_sector_publico_con_acto(self):
        m = _manual()
        acto = ActoAdministrativo(tipo="resolucion", numero="001", fecha=date(2026, 1, 1))
        m.publicar(es_sector_publico=True, acto=acto)
        assert m.es_borrador is False
        assert m.acto_administrativo == acto
        assert m.vigencia_desde == date.today()

    def test_publicar_sector_publico_sin_acto_error(self):
        m = _manual()
        with pytest.raises(ValueError, match="acto administrativo"):
            m.publicar(es_sector_publico=True, acto=None)

    def test_publicar_sector_privado_sin_acto_ok(self):
        m = _manual()
        m.publicar(es_sector_publico=False)
        assert m.es_borrador is False

    def test_publicar_sector_privado_con_acto_ok(self):
        m = _manual()
        acto = ActoAdministrativo(tipo="resolucion", numero="001", fecha=date(2026, 1, 1))
        m.publicar(es_sector_publico=False, acto=acto)
        assert m.acto_administrativo == acto


class TestCompararManuales:
    def test_sin_diferencias(self):
        m = _manual()
        diff = comparar_manuales(m, m)
        assert len(diff.campos_modificados) == 0

    def test_proposito_cambiado(self):
        a = _manual(version=1, proposito="Versión original")
        b = _manual(version=2, proposito="Versión actualizada")
        diff = comparar_manuales(a, b)
        assert any(c.campo == "proposito" for c in diff.campos_modificados)

    def test_funciones_diferentes_count(self):
        a = _manual(version=1, funciones_esenciales=[
            FuncionCargo(id=uuid4(), manual_id=uuid4(), descripcion="F1", orden=1),
        ])
        b = _manual(version=2, funciones_esenciales=[
            FuncionCargo(id=uuid4(), manual_id=uuid4(), descripcion="F1", orden=1),
            FuncionCargo(id=uuid4(), manual_id=uuid4(), descripcion="F2", orden=2),
        ])
        diff = comparar_manuales(a, b)
        assert any(c.campo == "funciones_esenciales" for c in diff.campos_modificados)

    def test_competencias_diferentes(self):
        a = _manual(version=1, competencias=[])
        b = _manual(version=2, competencias=[
            CompetenciaCargo(id=uuid4(), manual_id=uuid4(), competencia_id=uuid4(), nivel_dominio=NivelDominioRequerido.AVANZADO),
        ])
        diff = comparar_manuales(a, b)
        assert any(c.campo == "competencias" for c in diff.campos_modificados)

    def test_diff_version_numbers(self):
        a = _manual(version=1)
        b = _manual(version=3)
        diff = comparar_manuales(a, b)
        assert diff.version_a == 1
        assert diff.version_b == 3
