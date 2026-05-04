"""Tests M15 — Asistente IA Conversacional."""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import pytest

from nomina.modules.m15_asistente_ia.application.asistente_service import (
    AccesoDenegadoError,
    AsistenteService,
)
from nomina.modules.m15_asistente_ia.domain.asistente import (
    ConsultaUsuario,
    Intencion,
    Rol,
    clasificar_intencion,
)


def _c(texto, rol=Rol.EMPLEADO):
    return ConsultaUsuario(
        id=uuid4(), tenant_id=uuid4(), usuario_id=uuid4(),
        rol=rol, texto=texto, timestamp=datetime.now(timezone.utc),
    )


@pytest.mark.parametrize("texto,intencion_esperada", [
    ("cuántos días de vacaciones tengo?", Intencion.SALDO_VACACIONES),
    ("cuál fue mi último pago?", Intencion.ULTIMO_PAGO),
    ("tengo algún embargo?", Intencion.CONSULTAR_EMBARGOS),
    ("saldo de libranzas", Intencion.CONSULTAR_LIBRANZAS),
    ("histórico de pagos", Intencion.CONSULTAR_HISTORICO),
    ("mi incapacidad de enero", Intencion.INCAPACIDADES_PENDIENTES),
    ("necesito el certificado 220 para retención", Intencion.CERTIFICADO_INGRESOS),
    ("clima en bogotá", Intencion.DESCONOCIDA),
])
def test_clasificador(texto, intencion_esperada):
    assert clasificar_intencion(texto) == intencion_esperada


def test_responder_desconocida():
    svc = AsistenteService()
    r = svc.responder(_c("clima hoy"))
    assert r.intencion == Intencion.DESCONOCIDA
    assert not r.sensible


def test_responder_sin_handler():
    svc = AsistenteService()
    r = svc.responder(_c("saldo vacaciones"))
    assert r.intencion == Intencion.SALDO_VACACIONES
    assert "no disponible" in r.texto.lower()


def test_responder_con_handler():
    svc = AsistenteService()
    svc.registrar_handler(
        Intencion.SALDO_VACACIONES,
        lambda c: ("Tienes 15 días", {"dias": 15}),
    )
    r = svc.responder(_c("mis vacaciones"))
    assert r.datos == {"dias": 15}
    assert "15" in r.texto


def test_acceso_denegado_por_rol():
    svc = AsistenteService()
    # auditor no puede ver su propio certificado
    with pytest.raises(AccesoDenegadoError):
        svc.responder(_c("certificado 220", rol=Rol.AUDITOR))


def test_auditoria_registra_todo():
    svc = AsistenteService()
    svc.responder(_c("vacaciones"))
    svc.responder(_c("algo raro"))
    assert len(svc.auditoria()) == 2


def test_redactar_sensibles():
    svc = AsistenteService()
    t = svc.redactar_sensibles("Cédula 12345678 pago $2.000.000")
    assert "12345678" not in t
    assert "2.000.000" not in t
    assert "***" in t


def test_intencion_sensible_marcada():
    svc = AsistenteService()
    svc.registrar_handler(Intencion.ULTIMO_PAGO, lambda c: ("ok", {}))
    r = svc.responder(_c("último pago"))
    assert r.sensible
