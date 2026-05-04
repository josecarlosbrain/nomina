"""M12 — Liquidación Definitiva + Nómina Electrónica DIAN.

Marco normativo:
- CST art. 249/306: cesantías y prima de servicios.
- Ley 50/1990 art. 99: intereses a las cesantías = 12% anual.
- CST art. 65: indemnización moratoria por no pago al retiro (1 día de salario × día).
- Resolución DIAN 000013/2021 (y modificatorias): nómina electrónica NIE/NIAE, XML UBL.
- Decreto 1625/2016: retención en la fuente por ingresos laborales (art. 383 ET).

Decisiones legales materializadas en este módulo:
- **LEGAL-06**: XML DIAN debe incluir `cune` (código único de nómina electrónica),
  fecha de generación en zona America/Bogota, numeración consecutiva por tenant.
- **LEGAL-12** (in dubio pro operario): en el cálculo de cesantías/prima, si el
  salario base del último año es inferior al último salario, se usa el ÚLTIMO salario
  (más favorable al trabajador). También aplica a redondeo: siempre ROUND_CEILING
  al peso (a favor del trabajador).
- Factor de liquidación por días 360 (año comercial CST).
- Indemnización moratoria: solo si retiro por causa imputable al empleador y no pago
  en término. Sentinel para no aplicarla automáticamente.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m12_liquidacion_definitiva.domain.exceptions import (
    LiquidacionDefinitivaInvalidaError,
)
from nomina.modules.m12_liquidacion_definitiva.domain.liquidacion_definitiva import (
    LiquidacionDefinitiva,
    CausalRetiro,
)
from nomina.modules.m12_liquidacion_definitiva.application.definitiva_service import (
    DefinitivaService,
    ResumenDefinitiva,
)
from nomina.modules.m12_liquidacion_definitiva.application.dian_xml_service import (
    DianXmlService,
    DocumentoNominaElectronica,
)

SMLMV = Decimal("1423500")


@pytest.fixture
def svc():
    return DefinitivaService()


@pytest.fixture
def dian():
    return DianXmlService(nit_empleador="900123456", prefijo="NE")


# ------------- Validaciones básicas -------------

def test_fecha_retiro_menor_ingreso_rechaza(svc):
    with pytest.raises(LiquidacionDefinitivaInvalidaError):
        svc.calcular(
            vinculacion_id=uuid4(),
            fecha_ingreso=date(2025, 1, 1),
            fecha_retiro=date(2024, 1, 1),
            salario_base_ultimo=Decimal("3000000"),
            salario_promedio_anual=Decimal("3000000"),
            causal=CausalRetiro.RENUNCIA,
        )


def test_rechaza_float_en_salario(svc):
    with pytest.raises(TypeError):
        svc.calcular(
            vinculacion_id=uuid4(),
            fecha_ingreso=date(2024, 1, 1),
            fecha_retiro=date(2025, 1, 1),
            salario_base_ultimo=3000000.0,
            salario_promedio_anual=Decimal("3000000"),
            causal=CausalRetiro.RENUNCIA,
        )


# ------------- Cesantías (CST art. 249) -------------

def test_cesantias_1_año_es_1_salario(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    # 360 días × salario/360 = 3M (con factor redondeo CEILING puede sumar 1-2)
    assert abs(r.cesantias - Decimal("3000000")) <= Decimal("5")


def test_cesantias_medio_año_es_medio_salario(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2024, 7, 1),  # 180 días 360
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    assert abs(r.cesantias - Decimal("1500000")) <= Decimal("5")


# ------------- LEGAL-12 in dubio pro operario -------------

def test_LEGAL_12_usa_el_mayor_entre_base_y_promedio_cesantias(svc):
    """Si último > promedio, usa último. Si promedio > último, usa promedio."""
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3500000"),  # mayor
        causal=CausalRetiro.RENUNCIA,
    )
    # Debe usar 3.5M (más favorable)
    assert abs(r.cesantias - Decimal("3500000")) <= Decimal("5")


def test_LEGAL_12_ultimo_salario_mayor_que_promedio(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("4000000"),  # mayor
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    assert abs(r.cesantias - Decimal("4000000")) <= Decimal("5")


# ------------- Intereses cesantías 12% anual -------------

def test_intereses_cesantias_12_pct_año_completo(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    # cesantías ≈ 3M × 12% = 360000
    assert abs(r.intereses_cesantias - Decimal("360000")) <= Decimal("5")


def test_intereses_cesantias_proporcional_medio_año(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2024, 7, 1),  # 180 días
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    # cesantías 1.5M × 12% × 180/360 = 90000
    assert abs(r.intereses_cesantias - Decimal("90000")) <= Decimal("5")


# ------------- Prima de servicios -------------

def test_prima_servicios_año_completo(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    # prima = 1 salario año (15 días semestre × 2 = 30 días/año)
    assert abs(r.prima_servicios - Decimal("3000000")) <= Decimal("5")


# ------------- Vacaciones proporcionales -------------

def test_vacaciones_proporcionales_año_completo(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    # 15 días hábiles ≈ 15 días convención → 3M/30*15 = 1.5M
    assert abs(r.vacaciones - Decimal("1500000")) <= Decimal("5")


# ------------- Indemnización moratoria (CST art. 65) -------------

def test_indemnizacion_moratoria_NO_automatica_en_renuncia(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    assert r.indemnizacion_moratoria == Decimal("0")


def test_indemnizacion_moratoria_aplica_si_despido_injusto_y_solicitado(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.DESPIDO_INJUSTO,
        dias_mora_pago=30,
    )
    # 30 días × (3M/30) = 3M
    assert abs(r.indemnizacion_moratoria - Decimal("3000000")) <= Decimal("5")


# ------------- Total definitiva -------------

def test_total_definitiva_suma_conceptos(svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    suma = r.cesantias + r.intereses_cesantias + r.prima_servicios + r.vacaciones + r.indemnizacion_moratoria
    assert r.total == suma


# ------------- DIAN XML -------------

def test_dian_genera_cune_LEGAL_06(dian, svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    doc = dian.generar_documento(resumen=r, empleado_doc="80012345", consecutivo=1)
    assert doc.cune  # no vacío
    assert len(doc.cune) >= 32  # hash sha256 hex


def test_dian_consecutivo_por_tenant_LEGAL_06(dian, svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    doc1 = dian.generar_documento(resumen=r, empleado_doc="80012345", consecutivo=1)
    doc2 = dian.generar_documento(resumen=r, empleado_doc="80012345", consecutivo=2)
    assert doc1.numero == "NE1"
    assert doc2.numero == "NE2"
    assert doc1.cune != doc2.cune  # consecutivos distintos → cune distinto


def test_dian_xml_contiene_campos_obligatorios(dian, svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    doc = dian.generar_documento(resumen=r, empleado_doc="80012345", consecutivo=1)
    xml = doc.xml
    assert "<NominaIndividual" in xml or "<NominaElectronica" in xml
    assert "80012345" in xml
    assert "900123456" in xml  # NIT empleador
    assert doc.cune in xml
    assert "Cesantias" in xml or "cesantias" in xml.lower()


def test_dian_fecha_bogota_LEGAL_06(dian, svc):
    r = svc.calcular(
        vinculacion_id=uuid4(),
        fecha_ingreso=date(2024, 1, 1),
        fecha_retiro=date(2025, 1, 1),
        salario_base_ultimo=Decimal("3000000"),
        salario_promedio_anual=Decimal("3000000"),
        causal=CausalRetiro.RENUNCIA,
    )
    doc = dian.generar_documento(resumen=r, empleado_doc="80012345", consecutivo=1)
    # TZ Bogotá es -05:00
    assert "-05:00" in doc.fecha_generacion or doc.fecha_generacion.endswith("-05:00")
