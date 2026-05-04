"""Tests — Situaciones Administrativas domain entities."""
from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest

from nomina.modules.talento_humano.situaciones.domain.entities import (
    DuracionExcedidaError,
    EstadoSituacion,
    ImpactoNomina,
    SituacionAdministrativa,
    TipoSituacion,
    TransicionInvalidaError,
)


def _make(**kwargs):
    defaults = dict(
        id=uuid4(), tenant_id=uuid4(), vinculacion_id=uuid4(),
        tipo=TipoSituacion.COMISION_SERVICIOS,
        fecha_inicio=date(2026, 1, 1), fecha_fin=date(2026, 3, 31),
        acto_administrativo="Res. 001/2026", motivo="Asignación temporal",
        decreto_ref="Decreto 1083/2015",
    )
    defaults.update(kwargs)
    return SituacionAdministrativa(**defaults)


# ── State Machine ──────────────────────────────────────────────────────

class TestStateMachine:
    def test_solicitada_a_aprobada(self):
        s = _make()
        s.cambiar_estado(EstadoSituacion.APROBADA)
        assert s.estado == EstadoSituacion.APROBADA

    def test_solicitada_a_cancelada(self):
        s = _make()
        s.cambiar_estado(EstadoSituacion.CANCELADA)
        assert s.estado == EstadoSituacion.CANCELADA

    def test_aprobada_a_activa(self):
        s = _make()
        s.cambiar_estado(EstadoSituacion.APROBADA)
        s.cambiar_estado(EstadoSituacion.ACTIVA)
        assert s.estado == EstadoSituacion.ACTIVA

    def test_activa_a_finalizada(self):
        s = _make()
        s.cambiar_estado(EstadoSituacion.APROBADA)
        s.cambiar_estado(EstadoSituacion.ACTIVA)
        s.cambiar_estado(EstadoSituacion.FINALIZADA)
        assert s.estado == EstadoSituacion.FINALIZADA

    def test_transicion_invalida_solicitada_a_activa(self):
        s = _make()
        with pytest.raises(TransicionInvalidaError, match="inválida"):
            s.cambiar_estado(EstadoSituacion.ACTIVA)

    def test_transicion_invalida_finalizada_a_cualquiera(self):
        s = _make()
        s.cambiar_estado(EstadoSituacion.APROBADA)
        s.cambiar_estado(EstadoSituacion.ACTIVA)
        s.cambiar_estado(EstadoSituacion.FINALIZADA)
        with pytest.raises(TransicionInvalidaError):
            s.cambiar_estado(EstadoSituacion.ACTIVA)

    def test_transicion_invalida_cancelada_a_cualquiera(self):
        s = _make()
        s.cambiar_estado(EstadoSituacion.CANCELADA)
        with pytest.raises(TransicionInvalidaError):
            s.cambiar_estado(EstadoSituacion.APROBADA)


# ── Impacto Nómina ─────────────────────────────────────────────────────

class TestImpactoNomina:
    def test_comision_servicios_sin_impacto(self):
        s = _make(tipo=TipoSituacion.COMISION_SERVICIOS)
        assert s.impacto_nomina == ImpactoNomina.NINGUNO

    def test_licencia_no_remunerada_proporcional(self):
        s = _make(tipo=TipoSituacion.LICENCIA_NO_REMUNERADA)
        assert s.impacto_nomina == ImpactoNomina.DEDUCCION_PROPORCIONAL

    def test_suspension_total(self):
        s = _make(tipo=TipoSituacion.SUSPENSION)
        assert s.impacto_nomina == ImpactoNomina.DEDUCCION_TOTAL

    def test_permiso_sin_impacto(self):
        s = _make(tipo=TipoSituacion.PERMISO)
        assert s.impacto_nomina == ImpactoNomina.NINGUNO


# ── Validacion Decreto 1083/2015 ───────────────────────────────────────

class TestValidacionDecreto:
    def test_comision_servicios_dentro_limite(self):
        s = _make(
            tipo=TipoSituacion.COMISION_SERVICIOS,
            fecha_inicio=date(2026, 1, 1),
            fecha_fin=date(2026, 6, 30),
        )
        s.validar_duracion_decreto()  # no error

    def test_comision_servicios_excede_limite(self):
        s = _make(
            tipo=TipoSituacion.COMISION_SERVICIOS,
            fecha_inicio=date(2026, 1, 1),
            fecha_fin=date(2027, 6, 30),
        )
        with pytest.raises(DuracionExcedidaError, match="365"):
            s.validar_duracion_decreto()

    def test_permiso_excede_3_dias(self):
        s = _make(
            tipo=TipoSituacion.PERMISO,
            fecha_inicio=date(2026, 1, 1),
            fecha_fin=date(2026, 1, 10),
        )
        with pytest.raises(DuracionExcedidaError, match="3"):
            s.validar_duracion_decreto()

    def test_sector_privado_no_valida(self):
        s = _make(
            tipo=TipoSituacion.PERMISO,
            fecha_inicio=date(2026, 1, 1),
            fecha_fin=date(2026, 1, 10),
        )
        s.validar_duracion_decreto(es_sector_publico=False)  # no error


# ── Fechas ─────────────────────────────────────────────────────────────

class TestFechas:
    def test_fecha_fin_antes_inicio_error(self):
        with pytest.raises(ValueError, match="anterior"):
            _make(fecha_inicio=date(2026, 6, 1), fecha_fin=date(2026, 1, 1))

    def test_dias_calculados(self):
        s = _make(fecha_inicio=date(2026, 1, 1), fecha_fin=date(2026, 1, 31))
        assert s.dias == 31

    def test_fecha_fin_none_dias_hasta_hoy(self):
        s = _make(fecha_inicio=date(2026, 1, 1), fecha_fin=None)
        assert s.dias >= 1
