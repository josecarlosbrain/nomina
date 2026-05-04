"""M01 — Tests de dominio: EmpleadoPersona, Cargo, Vinculacion, ParametroNormativo."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m01_maestros.domain.entities import (
    Cargo,
    EmpleadoPersona,
    NivelCargo,
    ParametroNormativo,
    RegimenPensional,
    TipoDocumento,
    Vinculacion,
    VinculacionEstado,
)
from nomina.modules.m01_maestros.domain.exceptions import (
    CargoVigenciaInvalidError,
    CedulaInvalidError,
    FechaRetiroInvalidError,
    ParametroOverrideInvalidError,
    TransicionEstadoInvalidError,
)


# ---------------- BR-M01-09 cédula ----------------

@pytest.mark.parametrize("cedula", ["12345", "12345678901"])
def test_cedula_cc_fuera_de_rango_rechazada(cedula):
    with pytest.raises(CedulaInvalidError):
        EmpleadoPersona.validate_cedula(cedula, TipoDocumento.CC)


@pytest.mark.parametrize("cedula", ["123456", "1234567890"])
def test_cedula_cc_valida(cedula):
    EmpleadoPersona.validate_cedula(cedula, TipoDocumento.CC)


def test_cedula_cc_con_letras_rechazada():
    with pytest.raises(CedulaInvalidError):
        EmpleadoPersona.validate_cedula("12A45678", TipoDocumento.CC)


def test_pasaporte_permite_letras():
    EmpleadoPersona.validate_cedula("AB123456", TipoDocumento.PASAPORTE)


# ---------------- Cargo ----------------

def _cargo(ab=Decimal("1500000"), desde=date(2026, 1, 1), hasta=None):
    return Cargo(
        id=uuid4(),
        tenant_id=uuid4(),
        codigo="PROF01",
        denominacion="Profesional Universitario",
        nivel=NivelCargo.PROFESIONAL,
        grado_salarial="11",
        asignacion_basica=ab,
        clase_riesgo_arl="I",
        vigencia_desde=desde,
        vigencia_hasta=hasta,
    )


def test_cargo_ab_debe_ser_positiva():
    with pytest.raises(CargoVigenciaInvalidError):
        _cargo(ab=Decimal("0"))


def test_cargo_cerrado_es_inmutable():
    c = _cargo(hasta=date(2026, 12, 31))
    with pytest.raises(Exception):
        c.asignacion_basica = Decimal("2000000")  # debe fallar


def test_cargo_validate_ab_vs_smlmv():
    c = _cargo(ab=Decimal("1000000"))
    with pytest.raises(CargoVigenciaInvalidError, match="SMLMV"):
        c.validate_ab_against_smlmv(Decimal("1500000"))


def test_cargo_validate_ab_vs_smlmv_ok():
    c = _cargo(ab=Decimal("1500000"))
    c.validate_ab_against_smlmv(Decimal("1500000"))


# ---------------- Vinculacion estado ----------------

def _vinculacion(estado=VinculacionEstado.BORRADOR, fecha_ingreso=date(2026, 1, 15)):
    return Vinculacion(
        id=uuid4(),
        tenant_id=uuid4(),
        persona_id=uuid4(),
        cargo_id=uuid4(),
        tipo_nomina_id=uuid4(),
        fecha_ingreso=fecha_ingreso,
        regimen_pensional=RegimenPensional.RAIS,
        afp_codigo="PORVENIR",
        eps_codigo="SURA",
        cuenta_bancaria="1234567890",
        banco_codigo="051",
        estado=estado,
    )


def test_vinculacion_activate_desde_borrador():
    v = _vinculacion()
    v.activate()
    assert v.estado == VinculacionEstado.ACTIVA


def test_vinculacion_no_activa_desde_retirada():
    v = _vinculacion(estado=VinculacionEstado.RETIRADA)
    with pytest.raises(TransicionEstadoInvalidError):
        v.activate()


def test_vinculacion_retirar_fecha_anterior_a_ingreso_rechazada():
    v = _vinculacion(estado=VinculacionEstado.ACTIVA)
    with pytest.raises(FechaRetiroInvalidError):
        v.retirar(fecha_retiro=date(2025, 12, 31), motivo="x")


def test_vinculacion_retirar_transiciona_a_en_liquidacion():
    v = _vinculacion(estado=VinculacionEstado.ACTIVA)
    v.retirar(fecha_retiro=date(2026, 6, 30), motivo="voluntario")
    assert v.estado == VinculacionEstado.EN_LIQUIDACION
    assert v.fecha_retiro == date(2026, 6, 30)


def test_vinculacion_estados_activos_para_reingreso():
    assert VinculacionEstado.ACTIVA.es_activa()
    assert VinculacionEstado.EN_ENCARGO.es_activa()
    assert VinculacionEstado.SUSPENDIDA.es_activa()
    assert VinculacionEstado.EN_LICENCIA_NR.es_activa()
    assert not VinculacionEstado.BORRADOR.es_activa()
    assert not VinculacionEstado.EN_LIQUIDACION.es_activa()
    assert not VinculacionEstado.RETIRADA.es_activa()


# ---------------- ParametroNormativo LEGAL-04 ----------------

def test_parametro_override_tenant_debe_ser_mayor_o_igual_al_global():
    global_smlmv = ParametroNormativo(
        id=uuid4(),
        tenant_id=None,
        codigo="SMLMV",
        valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=None,
        documento_soporte="Decreto",
    )
    with pytest.raises(ParametroOverrideInvalidError, match="global"):
        ParametroNormativo.crear_override_tenant(
            tenant_id=uuid4(),
            codigo="SMLMV",
            valor=Decimal("1400000"),  # < global → inválido
            vigencia_desde=date(2026, 1, 1),
            global_actual=global_smlmv,
        )


def test_parametro_override_tenant_valido():
    global_smlmv = ParametroNormativo(
        id=uuid4(),
        tenant_id=None,
        codigo="SMLMV",
        valor=Decimal("1500000"),
        vigencia_desde=date(2026, 1, 1),
        vigencia_hasta=None,
        documento_soporte="Decreto",
    )
    p = ParametroNormativo.crear_override_tenant(
        tenant_id=uuid4(),
        codigo="SMLMV",
        valor=Decimal("1600000"),
        vigencia_desde=date(2026, 1, 1),
        global_actual=global_smlmv,
    )
    assert p.tenant_id is not None
    assert p.valor == Decimal("1600000")
