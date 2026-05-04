"""M05 — Tipos de Nómina: empleados públicos, pensionados (LEGAL-09/10), aprendices (LEGAL-11)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m05_tipos_nomina.application.tipo_nomina_service import (
    TipoNominaService,
)
from nomina.modules.m05_tipos_nomina.domain.exceptions import (
    MesadaCatorceNoAplicaError,
    TipoNominaInvalidError,
)
from nomina.modules.m05_tipos_nomina.domain.tipo_nomina import (
    Pensionado,
    RegimenPensional,
    TipoNomina,
    TipoNominaCodigo,
)


SMLMV = Decimal("1300000")


# ---------------- Catálogo TipoNomina ----------------

def test_catalogo_tipos_nomina_mvp():
    svc = TipoNominaService()
    codigos = {t.codigo for t in svc.catalogo_mvp()}
    assert TipoNominaCodigo.EMPLEADO_PUBLICO in codigos
    assert TipoNominaCodigo.PENSIONADO in codigos
    assert TipoNominaCodigo.APRENDIZ_SENA in codigos


def test_tipo_nomina_codigo_desconocido():
    with pytest.raises(TipoNominaInvalidError):
        TipoNomina(
            id=uuid4(),
            tenant_id=uuid4(),
            codigo="CUSTOM",  # no está en TipoNominaCodigo
            nombre="X",
            periodicidad="MENSUAL",
        )


def test_tipo_nomina_codigo_sistema_valido():
    t = TipoNomina(
        id=uuid4(),
        tenant_id=uuid4(),
        codigo="TN-0001",
        nombre="Tipo automático",
        periodicidad="QUINCENAL",
    )
    assert t.codigo == "TN-0001"


# ---------------- LEGAL-09: pensionados pagan 12% salud sobre mesada ----------------

def test_pensionado_aporte_salud_es_12_pct_sobre_mesada_LEGAL_09():
    """LEGAL-09: Art. 204 Ley 100 — pensionado aporta 12% sobre mesada,
    NO 4% (bug S2 deprecated que usaba tasa de activo)."""
    svc = TipoNominaService()
    mesada = Decimal("3000000")
    aporte = svc.calcular_aporte_salud_pensionado(mesada)
    assert aporte == Decimal("360000")  # 12% ceiling al peso


def test_pensionado_aporte_salud_con_mesada_no_redonda():
    svc = TipoNominaService()
    mesada = Decimal("1234567")
    # 12% = 148148.04 → ceiling = 148149
    assert svc.calcular_aporte_salud_pensionado(mesada) == Decimal("148149")


# ---------------- LEGAL-10: mesada 14 solo prima media pre-2011 ----------------

def test_mesada_14_aplica_pensionado_rpm_anterior_2011_LEGAL_10():
    """LEGAL-10: mesada 14 SOLO a pensionados del RPM con derecho causado antes
    del 31-jul-2011 (Acto Legislativo 01/2005 art. 1 transitorio)."""
    svc = TipoNominaService()
    p = Pensionado(
        vinculacion_id=uuid4(),
        regimen=RegimenPensional.RPM,
        fecha_reconocimiento=date(2010, 6, 1),
        mesada=Decimal("2000000"),
    )
    assert svc.aplica_mesada_catorce(p) is True


def test_mesada_14_NO_aplica_pensionado_rpm_posterior_julio_2011_LEGAL_10():
    svc = TipoNominaService()
    p = Pensionado(
        vinculacion_id=uuid4(),
        regimen=RegimenPensional.RPM,
        fecha_reconocimiento=date(2011, 8, 1),
        mesada=Decimal("2000000"),
    )
    assert svc.aplica_mesada_catorce(p) is False


def test_mesada_14_NO_aplica_pensionado_rais_LEGAL_10():
    """Los del régimen de ahorro individual nunca tuvieron derecho a mesada 14."""
    svc = TipoNominaService()
    p = Pensionado(
        vinculacion_id=uuid4(),
        regimen=RegimenPensional.RAIS,
        fecha_reconocimiento=date(2009, 1, 1),
        mesada=Decimal("2000000"),
    )
    assert svc.aplica_mesada_catorce(p) is False


def test_calcular_mesada_14_monto_igual_a_mesada_mensual():
    svc = TipoNominaService()
    p = Pensionado(
        vinculacion_id=uuid4(),
        regimen=RegimenPensional.RPM,
        fecha_reconocimiento=date(2008, 1, 1),
        mesada=Decimal("2500000"),
    )
    assert svc.calcular_mesada_catorce(p) == Decimal("2500000")


def test_calcular_mesada_14_rechaza_si_no_aplica():
    svc = TipoNominaService()
    p = Pensionado(
        vinculacion_id=uuid4(),
        regimen=RegimenPensional.RAIS,
        fecha_reconocimiento=date(2008, 1, 1),
        mesada=Decimal("2500000"),
    )
    with pytest.raises(MesadaCatorceNoAplicaError):
        svc.calcular_mesada_catorce(p)


def test_mesada_14_limite_25_smlmv_topeada():
    """Art. 1 AL 01/2005: mesadas > 3 SMLMV no tienen mesada 14. Para el MVP
    aplicamos la regla: si mesada > 3 SMLMV, no aplica."""
    svc = TipoNominaService()
    p = Pensionado(
        vinculacion_id=uuid4(),
        regimen=RegimenPensional.RPM,
        fecha_reconocimiento=date(2008, 1, 1),
        mesada=SMLMV * 4,  # > 3 SMLMV
    )
    assert svc.aplica_mesada_catorce(p, smlmv=SMLMV) is False


# ---------------- LEGAL-11: aprendices SENA simplificados ----------------

def test_aprendiz_sena_sin_aportes_devuelve_warning_LEGAL_11():
    """LEGAL-11: en MVP los aprendices no generan aportes parafiscales/pensión;
    se emite warning LEGAL-DEBT-01 para tratamiento completo post-MVP."""
    svc = TipoNominaService()
    resumen = svc.calcular_aportes_aprendiz_sena(apoyo_sostenimiento=SMLMV)
    assert resumen.salud == Decimal("0")
    assert resumen.pension == Decimal("0")
    assert resumen.arl > Decimal("0")  # ARL sí es obligatorio
    assert any("LEGAL-DEBT-01" in w for w in resumen.warnings)


def test_aprendiz_sena_arl_riesgo_i():
    """Aprendices: ARL riesgo I (0.522%) por defecto."""
    svc = TipoNominaService()
    resumen = svc.calcular_aportes_aprendiz_sena(
        apoyo_sostenimiento=Decimal("1000000"), tarifa_arl=Decimal("0.00522")
    )
    # 1000000 * 0.00522 = 5220 → ceiling 5220
    assert resumen.arl == Decimal("5220")


# ---------------- Empleado público: cálculo normal (sanity) ----------------

def test_empleado_publico_usa_tarifas_activo():
    svc = TipoNominaService()
    res = svc.calcular_aportes_empleado_publico(ibc=Decimal("2000000"))
    assert res.salud == Decimal("80000")   # 4%
    assert res.pension == Decimal("80000")  # 4%
