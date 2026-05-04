"""Tests — Selección domain entities."""
from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest

from nomina.modules.talento_humano.seleccion.domain.entities import (
    Convocatoria, EstadoConvocatoria, TransicionConvocatoriaError,
)


class TestConvocatoria:
    def _make(self, **kw):
        defaults = dict(
            id=uuid4(), tenant_id=uuid4(), cargo_id=uuid4(),
            dependencia_id=None, requisitos_texto=None,
            fecha_apertura=date(2026, 1, 1), fecha_cierre=date(2026, 3, 31),
        )
        defaults.update(kw)
        return Convocatoria(**defaults)

    def test_crear_ok(self):
        c = self._make()
        assert c.estado == EstadoConvocatoria.ABIERTA

    def test_fecha_cierre_antes_apertura_error(self):
        with pytest.raises(ValueError, match="anterior"):
            self._make(fecha_apertura=date(2026, 6, 1), fecha_cierre=date(2026, 1, 1))

    def test_flujo_completo(self):
        c = self._make()
        c.cambiar_estado(EstadoConvocatoria.INSCRIPCION)
        c.cambiar_estado(EstadoConvocatoria.EVALUACION)
        c.cambiar_estado(EstadoConvocatoria.SELECCION)
        c.cambiar_estado(EstadoConvocatoria.CERRADA)
        assert c.estado == EstadoConvocatoria.CERRADA

    def test_desierta(self):
        c = self._make()
        c.cambiar_estado(EstadoConvocatoria.INSCRIPCION)
        c.cambiar_estado(EstadoConvocatoria.EVALUACION)
        c.cambiar_estado(EstadoConvocatoria.SELECCION)
        c.cambiar_estado(EstadoConvocatoria.CERRADA_DESIERTA)
        assert c.estado == EstadoConvocatoria.CERRADA_DESIERTA

    def test_transicion_invalida_abierta_a_evaluacion(self):
        c = self._make()
        with pytest.raises(TransicionConvocatoriaError):
            c.cambiar_estado(EstadoConvocatoria.EVALUACION)

    def test_transicion_invalida_cerrada(self):
        c = self._make()
        c.cambiar_estado(EstadoConvocatoria.INSCRIPCION)
        c.cambiar_estado(EstadoConvocatoria.EVALUACION)
        c.cambiar_estado(EstadoConvocatoria.SELECCION)
        c.cambiar_estado(EstadoConvocatoria.CERRADA)
        with pytest.raises(TransicionConvocatoriaError):
            c.cambiar_estado(EstadoConvocatoria.ABIERTA)
