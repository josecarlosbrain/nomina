"""Tests — Evaluación de Desempeño domain entities."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.evaluacion.desempeno.domain.entities import (
    CalificacionDesempeno,
    CompromisoLaboral,
    CompetenciaEvaluacion,
    EscalaCalificacion,
    EstadoPeriodoEval,
    PeriodoEvaluacion,
    PesosInvalidosError,
    TransicionPeriodoError,
    calcular_puntaje_total,
)


def _periodo(**kw):
    defaults = dict(
        id=uuid4(), tenant_id=uuid4(), nombre="2026",
        fecha_inicio=date(2026, 2, 1), fecha_fin=date(2027, 1, 31),
    )
    defaults.update(kw)
    return PeriodoEvaluacion(**defaults)


def _escalas(periodo_id=None):
    pid = periodo_id or uuid4()
    return [
        EscalaCalificacion(id=uuid4(), periodo_id=pid, nombre="Sobresaliente", rango_min=Decimal("90"), rango_max=Decimal("100")),
        EscalaCalificacion(id=uuid4(), periodo_id=pid, nombre="Satisfactorio", rango_min=Decimal("70"), rango_max=Decimal("89.99")),
        EscalaCalificacion(id=uuid4(), periodo_id=pid, nombre="No satisfactorio", rango_min=Decimal("0"), rango_max=Decimal("69.99")),
    ]


# ── State Machine ──────────────────────────────────────────────────────

class TestPeriodoStateMachine:
    def test_flujo_completo(self):
        p = _periodo(escalas=_escalas())
        p.cambiar_estado(EstadoPeriodoEval.CONCERTACION)
        p.cambiar_estado(EstadoPeriodoEval.SEGUIMIENTO)
        p.cambiar_estado(EstadoPeriodoEval.CALIFICACION)
        p.cambiar_estado(EstadoPeriodoEval.CERRADO)
        assert p.estado == EstadoPeriodoEval.CERRADO

    def test_no_concertar_sin_escalas(self):
        p = _periodo()  # sin escalas
        with pytest.raises(TransicionPeriodoError, match="escalas"):
            p.cambiar_estado(EstadoPeriodoEval.CONCERTACION)

    def test_transicion_invalida(self):
        p = _periodo(escalas=_escalas())
        with pytest.raises(TransicionPeriodoError):
            p.cambiar_estado(EstadoPeriodoEval.CALIFICACION)  # skip concertacion

    def test_cerrado_no_cambia(self):
        p = _periodo(escalas=_escalas())
        p.cambiar_estado(EstadoPeriodoEval.CONCERTACION)
        p.cambiar_estado(EstadoPeriodoEval.SEGUIMIENTO)
        p.cambiar_estado(EstadoPeriodoEval.CALIFICACION)
        p.cambiar_estado(EstadoPeriodoEval.CERRADO)
        with pytest.raises(TransicionPeriodoError):
            p.cambiar_estado(EstadoPeriodoEval.CONFIGURACION)


# ── Pesos ──────────────────────────────────────────────────────────────

class TestPesos:
    def test_pesos_validos(self):
        p = _periodo()
        p.configurar_pesos(Decimal("60"), Decimal("40"))
        assert p.peso_compromisos == Decimal("60")

    def test_pesos_no_suman_100(self):
        p = _periodo()
        with pytest.raises(PesosInvalidosError):
            p.configurar_pesos(Decimal("50"), Decimal("30"))


# ── Asignar Nivel ──────────────────────────────────────────────────────

class TestAsignarNivel:
    def test_sobresaliente(self):
        p = _periodo(escalas=_escalas())
        assert p.asignar_nivel(Decimal("92")) == "Sobresaliente"

    def test_satisfactorio(self):
        p = _periodo(escalas=_escalas())
        assert p.asignar_nivel(Decimal("75")) == "Satisfactorio"

    def test_no_satisfactorio(self):
        p = _periodo(escalas=_escalas())
        assert p.asignar_nivel(Decimal("50")) == "No satisfactorio"

    def test_limite_90_es_sobresaliente(self):
        p = _periodo(escalas=_escalas())
        assert p.asignar_nivel(Decimal("90")) == "Sobresaliente"


# ── Calcular Puntaje Total ─────────────────────────────────────────────

class TestCalcularPuntaje:
    def test_puntaje_ponderado(self):
        compromisos = [
            CompromisoLaboral(id=uuid4(), tenant_id=uuid4(), periodo_id=uuid4(), vinculacion_id=uuid4(), descripcion="C1", peso_porcentual=Decimal("60"), meta="M1", resultado_puntaje=Decimal("80")),
            CompromisoLaboral(id=uuid4(), tenant_id=uuid4(), periodo_id=uuid4(), vinculacion_id=uuid4(), descripcion="C2", peso_porcentual=Decimal("40"), meta="M2", resultado_puntaje=Decimal("90")),
        ]
        comp_evals = [
            CompetenciaEvaluacion(id=uuid4(), tenant_id=uuid4(), periodo_id=uuid4(), vinculacion_id=uuid4(), competencia_id=uuid4(), puntaje=Decimal("85")),
        ]
        pc, pce, total = calcular_puntaje_total(compromisos, comp_evals, Decimal("70"), Decimal("30"))
        # compromisos: (80*60/100 + 90*40/100) = 48+36 = 84
        assert pc == Decimal("84.00")
        # competencias: 85
        assert pce == Decimal("85.00")
        # total: (84*70 + 85*30) / 100 = 5880+2550 / 100 = 84.30
        assert total == Decimal("84.30")

    def test_sin_compromisos(self):
        pc, pce, total = calcular_puntaje_total([], [], Decimal("70"), Decimal("30"))
        assert total == Decimal("0.00")

    def test_sin_competencias(self):
        compromisos = [
            CompromisoLaboral(id=uuid4(), tenant_id=uuid4(), periodo_id=uuid4(), vinculacion_id=uuid4(), descripcion="C1", peso_porcentual=Decimal("100"), meta="M1", resultado_puntaje=Decimal("90")),
        ]
        pc, pce, total = calcular_puntaje_total(compromisos, [], Decimal("100"), Decimal("0"))
        assert pc == Decimal("90.00")
        assert total == Decimal("90.00")


# ── Fechas ─────────────────────────────────────────────────────────────

class TestFechas:
    def test_fecha_fin_antes_inicio(self):
        with pytest.raises(ValueError):
            _periodo(fecha_inicio=date(2027, 1, 1), fecha_fin=date(2026, 1, 1))
