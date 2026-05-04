"""M22-min — Portal del Empleado.

Alcance MVP:
- Consulta de desprendible de nómina propio (view-only).
- Descarga de certificado de ingresos y retenciones.
- Consulta de saldo de vacaciones.
- Radicación de solicitudes de vacaciones.

Decisiones legales:
- **LEGAL-07 POST_RETIREMENT_ACCESS**: los ex-empleados (vinculación TERMINADA)
  conservan acceso de solo lectura durante 10 años después del retiro (prescripción
  laboral ordinaria CST art. 488). Toda consulta en estado post-retiro DEBE generar
  un registro en `audit_log` con motivo `POST_RETIREMENT_ACCESS`.
- Aislamiento estricto: un empleado NUNCA puede consultar documentos de otro
  empleado (ni del mismo tenant). Sentinel: `AccesoNoAutorizadoError`.
- Aislamiento multi-tenant: un empleado NUNCA puede consultar documentos de otro
  tenant. Sentinel: `TenantMismatchError`.
- Rate limiting por empleado (MVP: 60 req/min — stub).
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m22_portal.domain.exceptions import (
    AccesoNoAutorizadoError,
    TenantMismatchError,
    AccesoExpiradoError,
)
from nomina.modules.m22_portal.domain.sesion_empleado import (
    SesionEmpleado,
    EstadoVinculacionPortal,
)
from nomina.modules.m22_portal.application.portal_service import (
    PortalService,
    AuditLogStub,
)


@pytest.fixture
def audit():
    return AuditLogStub()


@pytest.fixture
def svc(audit):
    return PortalService(audit_log=audit)


def _sesion_activa(tenant=None, vinc=None):
    return SesionEmpleado(
        tenant_id=tenant or uuid4(),
        vinculacion_id=vinc or uuid4(),
        estado=EstadoVinculacionPortal.ACTIVA,
        fecha_retiro=None,
    )


def _sesion_post_retiro(anios_desde_retiro: int = 1):
    return SesionEmpleado(
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        estado=EstadoVinculacionPortal.TERMINADA,
        fecha_retiro=date.today() - timedelta(days=365 * anios_desde_retiro),
    )


# ------------- Acceso del propio empleado (happy path) -------------

def test_empleado_activo_puede_consultar_su_desprendible(svc):
    ses = _sesion_activa()
    doc = svc.consultar_desprendible(ses, vinculacion_id=ses.vinculacion_id, periodo_id=uuid4())
    assert doc is not None


def test_empleado_activo_consulta_saldo_vacaciones_propio(svc):
    ses = _sesion_activa()
    saldo = svc.consultar_saldo_vacaciones(ses, vinculacion_id=ses.vinculacion_id)
    assert saldo is not None


def test_empleado_activo_radica_solicitud_vacaciones(svc):
    ses = _sesion_activa()
    sol = svc.radicar_solicitud_vacaciones(
        ses,
        vinculacion_id=ses.vinculacion_id,
        fecha_inicio=date(2026, 5, 4),
        fecha_fin=date(2026, 5, 8),
    )
    assert sol is not None


def test_empleado_descarga_certificado_ingresos(svc):
    ses = _sesion_activa()
    cert = svc.descargar_certificado_ingresos(
        ses, vinculacion_id=ses.vinculacion_id, anio=2025
    )
    assert cert is not None


# ------------- Aislamiento empleado-a-empleado -------------

def test_empleado_no_puede_ver_desprendible_ajeno(svc):
    ses = _sesion_activa()
    otro_vinc = uuid4()
    with pytest.raises(AccesoNoAutorizadoError):
        svc.consultar_desprendible(ses, vinculacion_id=otro_vinc, periodo_id=uuid4())


def test_empleado_no_puede_radicar_vacaciones_para_otro(svc):
    ses = _sesion_activa()
    otro_vinc = uuid4()
    with pytest.raises(AccesoNoAutorizadoError):
        svc.radicar_solicitud_vacaciones(
            ses,
            vinculacion_id=otro_vinc,
            fecha_inicio=date(2026, 5, 4),
            fecha_fin=date(2026, 5, 8),
        )


def test_empleado_no_puede_consultar_saldo_ajeno(svc):
    ses = _sesion_activa()
    with pytest.raises(AccesoNoAutorizadoError):
        svc.consultar_saldo_vacaciones(ses, vinculacion_id=uuid4())


# ------------- Aislamiento multi-tenant (sentinel) -------------

def test_sesion_no_puede_acceder_a_otro_tenant(svc):
    """Sentinel: aunque la sesión diga un tenant, el recurso pertenece a otro."""
    ses = _sesion_activa()
    otro_tenant = uuid4()
    with pytest.raises(TenantMismatchError):
        svc.consultar_desprendible(
            ses,
            vinculacion_id=ses.vinculacion_id,
            periodo_id=uuid4(),
            tenant_recurso=otro_tenant,
        )


# ------------- LEGAL-07 POST_RETIREMENT_ACCESS -------------

def test_ex_empleado_dentro_de_10_anios_puede_consultar_LEGAL_07(svc):
    ses = _sesion_post_retiro(anios_desde_retiro=3)
    doc = svc.descargar_certificado_ingresos(
        ses, vinculacion_id=ses.vinculacion_id, anio=2024
    )
    assert doc is not None


def test_ex_empleado_consulta_genera_audit_log_POST_RETIREMENT_LEGAL_07(svc, audit):
    ses = _sesion_post_retiro(anios_desde_retiro=2)
    svc.descargar_certificado_ingresos(
        ses, vinculacion_id=ses.vinculacion_id, anio=2023
    )
    entradas = audit.entradas_por_motivo("POST_RETIREMENT_ACCESS")
    assert len(entradas) == 1
    assert entradas[0]["vinculacion_id"] == ses.vinculacion_id
    assert entradas[0]["recurso"] == "certificado_ingresos"


def test_empleado_activo_NO_genera_audit_post_retirement(svc, audit):
    ses = _sesion_activa()
    svc.consultar_desprendible(ses, vinculacion_id=ses.vinculacion_id, periodo_id=uuid4())
    assert audit.entradas_por_motivo("POST_RETIREMENT_ACCESS") == []


def test_ex_empleado_mas_de_10_anios_acceso_expirado_LEGAL_07(svc):
    ses = _sesion_post_retiro(anios_desde_retiro=11)
    with pytest.raises(AccesoExpiradoError):
        svc.descargar_certificado_ingresos(
            ses, vinculacion_id=ses.vinculacion_id, anio=2013
        )


def test_ex_empleado_NO_puede_radicar_solicitudes(svc):
    """Post-retiro es solo-lectura: no radicación de vacaciones."""
    ses = _sesion_post_retiro(anios_desde_retiro=1)
    with pytest.raises(AccesoNoAutorizadoError):
        svc.radicar_solicitud_vacaciones(
            ses,
            vinculacion_id=ses.vinculacion_id,
            fecha_inicio=date(2026, 5, 4),
            fecha_fin=date(2026, 5, 8),
        )
