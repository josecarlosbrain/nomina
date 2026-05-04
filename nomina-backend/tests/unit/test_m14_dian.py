"""Tests M14 — DIAN Nómina Electrónica (Res. 000013/2021)."""
from __future__ import annotations

from datetime import date, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m14_dian.application.transmision_service import (
    DianClienteStub,
    TransmisionService,
)
from nomina.modules.m14_dian.application.ubl_builder import UblBuilder
from nomina.modules.m14_dian.domain.documento import (
    BOGOTA_TZ,
    CorreccionVencidaError,
    DIAS_ALERTA_CERTIFICADO,
    Deduccion,
    Devengo,
    DocumentoInmutableError,
    DocumentoNomina,
    EstadoDian,
    TipoDocumentoDian,
    TransmisionVencidaError,
    certificado_requiere_alerta,
    retencion_activa,
)


def _doc(fecha_gen=None, estado=None, cune="a" * 64):
    fg = fecha_gen or datetime(2026, 2, 5, 9, 0, tzinfo=BOGOTA_TZ)
    d = DocumentoNomina(
        id=uuid4(),
        tenant_id=uuid4(),
        tipo=TipoDocumentoDian.NOMINA_INDIVIDUAL,
        numero="N-001",
        periodo_id=uuid4(),
        empleado_documento="8888",
        empleado_nombre="Ana",
        periodo_inicio=date(2026, 1, 1),
        periodo_fin=date(2026, 1, 31),
        fecha_gen=fg,
        devengos=[Devengo("0101", "Sueldo", Decimal("2000000"))],
        deducciones=[Deduccion("0201", "Salud", Decimal("80000"))],
        total_devengos=Decimal("2000000"),
        total_deducciones=Decimal("80000"),
        comprobante_total=Decimal("1920000"),
        cune=cune,
    )
    if estado is not None:
        d.estado = estado
    return d


def test_cune_requiere_sha256_64_chars():
    with pytest.raises(ValueError):
        DocumentoNomina(
            id=uuid4(), tenant_id=uuid4(), tipo=TipoDocumentoDian.NOMINA_INDIVIDUAL,
            numero="N-001", periodo_id=uuid4(), empleado_documento="8",
            empleado_nombre="A", periodo_inicio=date(2026, 1, 1),
            periodo_fin=date(2026, 1, 31), fecha_gen=datetime.now(BOGOTA_TZ),
            devengos=[], deducciones=[], total_devengos=Decimal("0"),
            total_deducciones=Decimal("0"), comprobante_total=Decimal("0"),
            cune="short",
        )


def test_maquina_estados_feliz():
    d = _doc()
    d.firmar("<xml/>")
    assert d.estado == EstadoDian.FIRMADO
    d.transmitir(datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    assert d.estado == EstadoDian.TRANSMITIDO
    d.aceptar()
    assert d.estado == EstadoDian.ACEPTADA


def test_transmision_fuera_del_plazo_falla():
    d = _doc()
    d.firmar("<xml/>")
    with pytest.raises(TransmisionVencidaError):
        d.transmitir(datetime(2026, 2, 20, 10, 0, tzinfo=BOGOTA_TZ))


def test_no_se_puede_firmar_aceptado():
    d = _doc(estado=EstadoDian.ACEPTADA)
    with pytest.raises(DocumentoInmutableError):
        d.firmar("<xml/>")


def test_emitir_ajuste_dentro_de_3_dias():
    d = _doc()
    d.firmar("<xml/>")
    d.transmitir(datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    d.aceptar()
    aj = d.emitir_ajuste("N-001-AJ1", hoy=date(2026, 2, 7))
    assert aj.tipo == TipoDocumentoDian.NOMINA_AJUSTE
    assert aj.documento_referencia_id == d.id
    assert aj.version_ajuste == 1
    assert d.estado == EstadoDian.CORREGIDO


def test_emitir_ajuste_tardio_falla():
    d = _doc()
    d.firmar("<xml/>")
    d.transmitir(datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    d.aceptar()
    with pytest.raises(CorreccionVencidaError):
        d.emitir_ajuste("N-001-AJ1", hoy=date(2026, 2, 15))


def test_alerta_certificado_30_dias():
    hoy = date(2026, 4, 1)
    assert certificado_requiere_alerta(hoy, date(2026, 4, 20))
    assert not certificado_requiere_alerta(hoy, date(2026, 6, 1))


def test_retencion_5_anios():
    assert retencion_activa(date(2029, 1, 1), date(2026, 1, 1))
    assert not retencion_activa(date(2032, 1, 1), date(2026, 1, 1))


# --- UBL builder ---

def test_ubl_contiene_elementos_obligatorios():
    b = UblBuilder(nit_empleador="900123456", software_id="SW1", software_pin="PIN")
    d = _doc()
    xml = b.build_xml(d)
    assert "<NominaIndividual" in xml
    assert "<Empleador>" in xml
    assert "<NIT>900123456</NIT>" in xml
    assert "<Trabajador>" in xml
    assert "<NumeroDocumento>8888</NumeroDocumento>" in xml
    assert "<Devengados>" in xml
    assert "<Deducciones>" in xml
    assert "<CUNE>" in xml
    assert "UBLExtensions" in xml  # placeholder firma (ubl: namespace)


def test_ubl_ajuste_incluye_nota_ajuste():
    b = UblBuilder("900", "SW", "PIN")
    d = _doc()
    d.firmar("<x/>")
    d.transmitir(datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    d.aceptar()
    aj = d.emitir_ajuste("N-AJ", hoy=date(2026, 2, 6))
    xml = b.build_xml(aj)
    assert "<NotaAjuste>" in xml
    assert "<VersionAjuste>1</VersionAjuste>" in xml


def test_cune_es_sha256():
    b = UblBuilder("900", "SW", "PIN")
    cune = b.calcular_cune("N-1", "8888", Decimal("1920000"), "2026-02-05T09:00:00-05:00")
    assert len(cune) == 64
    assert all(c in "0123456789abcdef" for c in cune)


def test_cune_determinista_mismos_inputs():
    b = UblBuilder("900", "SW", "PIN")
    c1 = b.calcular_cune("N-1", "8", Decimal("100"), "F")
    c2 = b.calcular_cune("N-1", "8", Decimal("100"), "F")
    assert c1 == c2


def test_cune_cambia_con_total():
    b = UblBuilder("900", "SW", "PIN")
    c1 = b.calcular_cune("N-1", "8", Decimal("100"), "F")
    c2 = b.calcular_cune("N-1", "8", Decimal("101"), "F")
    assert c1 != c2


# --- Transmisión con reintentos ---

def test_transmision_exitosa_sin_reintentos():
    cli = DianClienteStub(fallar_primeros=0)
    svc = TransmisionService(cli, max_reintentos=3)
    d = _doc()
    d.firmar("<xml/>")
    res = svc.transmitir(d, ahora=datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    assert res.ok and res.intentos == 1


def test_transmision_con_reintentos_exitosa():
    cli = DianClienteStub(fallar_primeros=2)
    svc = TransmisionService(cli, max_reintentos=5)
    d = _doc()
    d.firmar("<xml/>")
    res = svc.transmitir(d, ahora=datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    assert res.ok and res.intentos == 3


def test_transmision_fallida_agota_reintentos():
    cli = DianClienteStub(fallar_primeros=10)
    svc = TransmisionService(cli, max_reintentos=3)
    d = _doc()
    d.firmar("<xml/>")
    res = svc.transmitir(d, ahora=datetime(2026, 2, 5, 10, 0, tzinfo=BOGOTA_TZ))
    assert not res.ok and res.intentos == 3
    assert d.estado == EstadoDian.FIRMADO  # no se transmite


def test_constante_alerta_cert():
    assert DIAS_ALERTA_CERTIFICADO == 30
