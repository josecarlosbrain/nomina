"""Tests M18 — Portal Operadoras Libranza."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m18_portal_operadoras.application.portal_service import (
    PortalOperadorasService,
)
from nomina.modules.m18_portal_operadoras.domain.portal import (
    ConsultaCupoRequest,
    OperadoraEstado,
    OperadoraLibranza,
    PortalError,
)


def _op(estado=OperadoraEstado.ACTIVA):
    return OperadoraLibranza(
        id=uuid4(), nit="900111", codigo_runeol="RUNEOL001",
        razon_social="Coop A", email_contacto="a@a.com",
        estado=estado, inscrita_superfinanciera=True,
    )


def test_operadora_sin_runeol():
    with pytest.raises(PortalError):
        OperadoraLibranza(
            id=uuid4(), nit="9", codigo_runeol="",
            razon_social="X", email_contacto="x@x.com",
        )


def test_emitir_api_key_ok():
    svc = PortalOperadorasService()
    op = _op()
    svc.registrar_operadora(op)
    now = datetime.now(timezone.utc)
    token, k = svc.emitir_api_key(op.id, now)
    assert len(token) > 20
    assert k.vigente(now)


def test_api_key_operadora_suspendida():
    svc = PortalOperadorasService()
    op = _op(estado=OperadoraEstado.SUSPENDIDA)
    svc.registrar_operadora(op)
    with pytest.raises(PortalError):
        svc.emitir_api_key(op.id, datetime.now(timezone.utc))


def test_autenticar_ok_y_expirada():
    svc = PortalOperadorasService()
    op = _op()
    svc.registrar_operadora(op)
    ahora = datetime(2026, 1, 1, tzinfo=timezone.utc)
    token, k = svc.emitir_api_key(op.id, ahora)
    assert svc.autenticar(token, ahora + timedelta(days=10)) is k
    with pytest.raises(PortalError):
        svc.autenticar(token, ahora + timedelta(days=400))


def test_revocar():
    svc = PortalOperadorasService()
    op = _op()
    svc.registrar_operadora(op)
    token, _ = svc.emitir_api_key(op.id, datetime.now(timezone.utc))
    svc.revocar(token)
    with pytest.raises(PortalError):
        svc.autenticar(token, datetime.now(timezone.utc))


def test_consultar_cupo_con_disponibilidad():
    svc = PortalOperadorasService()
    req = ConsultaCupoRequest(
        empleado_documento="1", operadora_id=uuid4(),
        monto_mensual=Decimal("400000"), plazo_meses=24,
    )
    r = svc.consultar_cupo(req, neto_empleado=Decimal("2000000"),
                           libranzas_actuales=Decimal("200000"))
    assert r.tiene_cupo
    assert r.cupo_disponible == Decimal("800000")


def test_consultar_cupo_excede():
    svc = PortalOperadorasService()
    req = ConsultaCupoRequest(
        empleado_documento="1", operadora_id=uuid4(),
        monto_mensual=Decimal("900000"), plazo_meses=24,
    )
    r = svc.consultar_cupo(req, neto_empleado=Decimal("2000000"),
                           libranzas_actuales=Decimal("200000"))
    assert not r.tiene_cupo
    assert "excede" in r.motivo


def test_token_invalido():
    svc = PortalOperadorasService()
    with pytest.raises(PortalError):
        svc.autenticar("fake-token", datetime.now(timezone.utc))
