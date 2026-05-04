"""M03 — Encargos: fix "in dubio pro operario" (TITULAR en empate)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m01_maestros.domain.entities import Cargo, NivelCargo
from nomina.modules.m03_encargos.application.encargo_service import EncargoService
from nomina.modules.m03_encargos.domain.encargo import Encargo, EstadoEncargo
from nomina.modules.m03_encargos.domain.exceptions import (
    EncargoFechaInvalidaError,
    EncargoSolapadoError,
    TransicionEncargoInvalidaError,
)


def _cargo(ab, codigo="C", desde=date(2024, 1, 1)):
    return Cargo(
        id=uuid4(),
        tenant_id=uuid4(),
        codigo=codigo,
        denominacion="Cargo test",
        nivel=NivelCargo.PROFESIONAL,
        grado_salarial="01",
        asignacion_basica=Decimal(str(ab)),
        clase_riesgo_arl="I",
        vigencia_desde=desde,
        vigencia_hasta=None,
    )


def _encargo(ini, fin, estado=EstadoEncargo.VIGENTE):
    return Encargo(
        id=uuid4(),
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        cargo_titular_id=uuid4(),
        cargo_encargo_id=uuid4(),
        fecha_inicio=ini,
        fecha_fin=fin,
        acto_administrativo="Resolucion 001-2026",
        estado=estado,
    )


# ---- Encargo entity ----

def test_encargo_fecha_fin_menor_inicio_rechaza():
    with pytest.raises(EncargoFechaInvalidaError):
        _encargo(date(2026, 3, 1), date(2026, 2, 1))


def test_encargo_dias_inclusivo():
    e = _encargo(date(2026, 1, 1), date(2026, 1, 31))
    assert e.dias() == 31


def test_encargo_transicion_vigente_a_finalizado():
    e = _encargo(date(2026, 1, 1), date(2026, 1, 31))
    e.finalizar()
    assert e.estado == EstadoEncargo.FINALIZADO


def test_encargo_transicion_vigente_a_revocado():
    e = _encargo(date(2026, 1, 1), date(2026, 1, 31))
    e.revocar("acto anulado")
    assert e.estado == EstadoEncargo.REVOCADO


def test_encargo_no_se_puede_revocar_finalizado():
    e = _encargo(date(2026, 1, 1), date(2026, 1, 31), estado=EstadoEncargo.FINALIZADO)
    with pytest.raises(TransicionEncargoInvalidaError):
        e.revocar("tarde")


# ---- Service ----

def test_service_rechaza_solapamiento_con_otro_encargo_vigente():
    svc = EncargoService()
    existente = _encargo(date(2026, 1, 1), date(2026, 1, 31))
    with pytest.raises(EncargoSolapadoError):
        svc.validar_no_solapa([existente], date(2026, 1, 15), date(2026, 2, 15))


def test_service_permite_adyacente_sin_solapar():
    svc = EncargoService()
    existente = _encargo(date(2026, 1, 1), date(2026, 1, 31))
    svc.validar_no_solapa([existente], date(2026, 2, 1), date(2026, 2, 28))


def test_service_ignora_encargos_revocados_en_solapamiento():
    svc = EncargoService()
    revocado = _encargo(
        date(2026, 1, 1), date(2026, 1, 31), estado=EstadoEncargo.REVOCADO
    )
    svc.validar_no_solapa([revocado], date(2026, 1, 10), date(2026, 1, 20))


# ---- Cargo efectivo: in dubio pro operario ----

def test_cargo_efectivo_encargo_mayor_ab():
    svc = EncargoService()
    titular = _cargo(2000000)
    encargo = _cargo(3500000)
    efectivo = svc.cargo_efectivo_para_liquidacion(titular, encargo)
    assert efectivo is encargo


def test_cargo_efectivo_titular_mayor_ab_defensivo():
    """Caso defensivo: si el titular tuviera más AB que el encargo, retorna titular."""
    svc = EncargoService()
    titular = _cargo(3000000)
    encargo = _cargo(2500000)
    efectivo = svc.cargo_efectivo_para_liquidacion(titular, encargo)
    assert efectivo is titular


def test_cargo_efectivo_empate_devuelve_TITULAR_FIX_IN_DUBIO_PRO_OPERARIO():
    """FIX: en empate exacto de AB, se devuelve el TITULAR (in dubio pro operario).
    El algoritmo previo devolvía el encargo o indeterminado."""
    svc = EncargoService()
    titular = _cargo(2500000, codigo="T")
    encargo = _cargo(2500000, codigo="E")
    efectivo = svc.cargo_efectivo_para_liquidacion(titular, encargo)
    assert efectivo is titular
    assert efectivo.codigo == "T"


# ---- Genera segmento M04 tipo ENCARGO ----

def test_encargo_genera_snapshot_segmento_historia():
    svc = EncargoService()
    e = _encargo(date(2026, 1, 1), date(2026, 1, 31))
    seg = svc.a_segmento_historia(e)
    assert seg.fecha_inicio == e.fecha_inicio
    assert seg.fecha_fin == e.fecha_fin
    assert seg.vinculacion_id == e.vinculacion_id
    assert seg.tipo.value == "ENCARGO"
