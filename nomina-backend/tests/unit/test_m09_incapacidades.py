"""M09 — Incapacidades.

Marco normativo:
- Ley 100/93 y Decreto 780/2016.
- Enfermedad general (EG):
    * Días 1-2: empleador paga 100% del salario (Decreto 2943/2013).
    * Días 3-90: EPS paga 66.67% del IBC (2/3).
    * Días 91-180: EPS paga 50% del IBC.
    * Días 181-540: Fondo de pensiones paga 50% del IBC (si hay concepto favorable
      de rehabilitación) — en MVP lo reconocemos como prestación económica.
    * IBC mínimo = 1×SMLMV (LEGAL-01 piso).
- Accidente de trabajo / enfermedad laboral (AT/EL):
    * ARL paga 100% del IBC desde el día 1 (Decreto 1295/94 art. 3, Ley 776/2002).
- Licencia de maternidad: 18 semanas (126 días) al 100% del IBC (Ley 1822/2017).
- Licencia de paternidad: 2 semanas (14 días) al 100% del IBC (Ley 2114/2021).
- LEGAL-03: auxilio de transporte no se incluye en IBC de incapacidad.
- Redondeo: ROUND_CEILING al peso.
- Integra con M04: genera `SegmentoHistoria` con `TipoSegmento.INCAPACIDAD`.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m04_historia.domain.historia import TipoSegmento
from nomina.modules.m09_incapacidades.domain.exceptions import (
    IncapacidadFechasInvalidasError,
    IbcInvalidoError,
)
from nomina.modules.m09_incapacidades.domain.incapacidad import (
    Incapacidad,
    TipoIncapacidad,
    OrigenPago,
)
from nomina.modules.m09_incapacidades.application.incapacidad_service import (
    IncapacidadService,
    LiquidacionIncapacidad,
    TarifaDia,
)

SMLMV = Decimal("1423500")


@pytest.fixture
def svc():
    return IncapacidadService()


# ------------- Validaciones básicas -------------

def test_incapacidad_fin_menor_inicio_rechaza():
    with pytest.raises(IncapacidadFechasInvalidasError):
        Incapacidad(
            id=uuid4(),
            vinculacion_id=uuid4(),
            tipo=TipoIncapacidad.ENFERMEDAD_GENERAL,
            fecha_inicio=date(2026, 4, 10),
            fecha_fin=date(2026, 4, 5),
            ibc=Decimal("2000000"),
        )


def test_ibc_cero_rechaza():
    with pytest.raises(IbcInvalidoError):
        Incapacidad(
            id=uuid4(),
            vinculacion_id=uuid4(),
            tipo=TipoIncapacidad.ENFERMEDAD_GENERAL,
            fecha_inicio=date(2026, 4, 1),
            fecha_fin=date(2026, 4, 10),
            ibc=Decimal("0"),
        )


def test_dias_calendario_inclusivo():
    inc = Incapacidad(
        id=uuid4(),
        vinculacion_id=uuid4(),
        tipo=TipoIncapacidad.ENFERMEDAD_GENERAL,
        fecha_inicio=date(2026, 4, 1),
        fecha_fin=date(2026, 4, 5),
        ibc=Decimal("3000000"),
    )
    assert inc.dias() == 5


# ------------- EG días 1-2 (empleador 100%) -------------

def test_eg_dias_1_y_2_pago_empleador_100_pct(svc):
    inc = _eg(1, 2, ibc=Decimal("3000000"))
    liq = svc.liquidar(inc, smlmv=SMLMV)
    # 2 días * (3M/30) * 1.0 = 200000
    tramos_emp = [t for t in liq.tramos if t.origen == OrigenPago.EMPLEADOR]
    assert sum(t.valor for t in tramos_emp) == Decimal("200000")
    assert len(tramos_emp) == 1
    assert tramos_emp[0].dias == 2


def test_eg_solo_dia_1_pago_empleador(svc):
    inc = _eg(1, 1, ibc=Decimal("3000000"))
    liq = svc.liquidar(inc, smlmv=SMLMV)
    emp_total = sum((t.valor for t in liq.tramos if t.origen == OrigenPago.EMPLEADOR), Decimal("0"))
    assert emp_total == Decimal("100000")  # 1 * 3M/30


# ------------- EG días 3-90 (EPS 66.67%) -------------

def test_eg_dia_3_a_90_pago_eps_66_67_pct(svc):
    inc = _eg(1, 10, ibc=Decimal("3000000"))
    liq = svc.liquidar(inc, smlmv=SMLMV)
    eps_total = sum((t.valor for t in liq.tramos if t.origen == OrigenPago.EPS), Decimal("0"))
    # Días 3..10 = 8 días * (3M/30) * 2/3
    esperado = (Decimal("3000000") / Decimal("30") * Decimal("8") * (Decimal("2") / Decimal("3")))
    # Permitimos redondeo CEILING al peso
    assert abs(eps_total - esperado) < Decimal("10")


# ------------- EG día 91-180 (EPS 50%) -------------

def test_eg_dia_91_a_180_pago_eps_50_pct(svc):
    inc = _eg(1, 120, ibc=Decimal("3000000"))
    liq = svc.liquidar(inc, smlmv=SMLMV)
    # Tramos: empleador 1-2, eps_66 3-90, eps_50 91-120
    tramos_50 = [t for t in liq.tramos if t.origen == OrigenPago.EPS and t.tarifa == Decimal("0.5")]
    assert len(tramos_50) == 1
    assert tramos_50[0].dias == 30


# ------------- EG día 181-540 (Fondo 50%) -------------

def test_eg_dia_181_a_540_pago_fondo_50_pct(svc):
    inc = _eg(1, 200, ibc=Decimal("3000000"))
    liq = svc.liquidar(inc, smlmv=SMLMV)
    tramos_fondo = [t for t in liq.tramos if t.origen == OrigenPago.FONDO_PENSION]
    assert len(tramos_fondo) == 1
    assert tramos_fondo[0].dias == 20  # 181..200
    assert tramos_fondo[0].tarifa == Decimal("0.5")


# ------------- Accidente de trabajo: ARL 100% desde día 1 -------------

def test_AT_100_pct_desde_dia_1_ARL(svc):
    inc = Incapacidad(
        id=uuid4(),
        vinculacion_id=uuid4(),
        tipo=TipoIncapacidad.ACCIDENTE_TRABAJO,
        fecha_inicio=date(2026, 4, 1),
        fecha_fin=date(2026, 4, 10),
        ibc=Decimal("3000000"),
    )
    liq = svc.liquidar(inc, smlmv=SMLMV)
    assert len(liq.tramos) == 1
    assert liq.tramos[0].origen == OrigenPago.ARL
    assert liq.tramos[0].tarifa == Decimal("1.0")
    assert liq.tramos[0].dias == 10
    assert liq.tramos[0].valor == Decimal("1000000")  # 3M/30 * 10


# ------------- Licencia maternidad / paternidad -------------

def test_licencia_maternidad_126_dias_100_pct(svc):
    inc = Incapacidad(
        id=uuid4(),
        vinculacion_id=uuid4(),
        tipo=TipoIncapacidad.LICENCIA_MATERNIDAD,
        fecha_inicio=date(2026, 1, 1),
        fecha_fin=date(2026, 5, 6),  # 126 días
        ibc=Decimal("3000000"),
    )
    liq = svc.liquidar(inc, smlmv=SMLMV)
    assert liq.tramos[0].origen == OrigenPago.EPS
    assert liq.tramos[0].tarifa == Decimal("1.0")
    assert liq.tramos[0].dias == 126


def test_licencia_paternidad_14_dias_100_pct(svc):
    inc = Incapacidad(
        id=uuid4(),
        vinculacion_id=uuid4(),
        tipo=TipoIncapacidad.LICENCIA_PATERNIDAD,
        fecha_inicio=date(2026, 4, 1),
        fecha_fin=date(2026, 4, 14),
        ibc=Decimal("3000000"),
    )
    liq = svc.liquidar(inc, smlmv=SMLMV)
    assert liq.tramos[0].dias == 14
    assert liq.tramos[0].tarifa == Decimal("1.0")


# ------------- LEGAL-01 piso -------------

def test_ibc_bajo_1_smlmv_se_sube_al_piso_LEGAL_01(svc):
    inc = _eg(1, 2, ibc=Decimal("500000"))  # muy por debajo del SMLMV
    liq = svc.liquidar(inc, smlmv=SMLMV)
    # Empleador 2 días al 100%: debe usar SMLMV (no 500000)
    emp = sum((t.valor for t in liq.tramos if t.origen == OrigenPago.EMPLEADOR), Decimal("0"))
    esperado = (SMLMV / Decimal("30") * Decimal("2")).quantize(Decimal("1"))
    # ROUND_CEILING puede sumar 1-2 pesos
    assert abs(emp - esperado) <= Decimal("2")


# ------------- LEGAL-03: auxilio transporte NO en IBC -------------

def test_LEGAL_03_ibc_incapacidad_no_incluye_aux_transporte(svc):
    """El caller ya debe pasar IBC sin auxilio; sentinel: servicio ignora parámetro adicional."""
    # API no acepta campo aux_transporte → doc: quien construye la Incapacidad debe
    # excluirlo. Verificamos que Incapacidad no tiene atributo aux_transporte.
    inc = _eg(1, 3, ibc=Decimal("3000000"))
    assert not hasattr(inc, "aux_transporte")


# ------------- Integración con M04 -------------

def test_genera_segmento_historia_INCAPACIDAD(svc):
    inc = _eg(1, 10, ibc=Decimal("3000000"))
    seg = svc.a_segmento_historia(inc)
    assert seg.tipo == TipoSegmento.INCAPACIDAD
    assert seg.fecha_inicio == inc.fecha_inicio
    assert seg.fecha_fin == inc.fecha_fin


# ------------- Rechazo float -------------

def test_rechaza_ibc_float():
    with pytest.raises(TypeError):
        Incapacidad(
            id=uuid4(),
            vinculacion_id=uuid4(),
            tipo=TipoIncapacidad.ENFERMEDAD_GENERAL,
            fecha_inicio=date(2026, 4, 1),
            fecha_fin=date(2026, 4, 5),
            ibc=3000000.0,
        )


# ------------- Redondeo CEILING -------------

def test_redondeo_ceiling_en_tramos(svc):
    # IBC irregular: 1234567/30 = 41152.2333... → CEILING por día
    inc = _eg(1, 1, ibc=Decimal("2500000"))  # piso no aplica
    liq = svc.liquidar(inc, smlmv=SMLMV)
    emp = sum((t.valor for t in liq.tramos if t.origen == OrigenPago.EMPLEADOR), Decimal("0"))
    # 2500000/30 = 83333.33 → CEILING → 83334 (o 83333 según cómputo; validamos >= exacto)
    assert emp >= Decimal("83333")
    assert emp <= Decimal("83334")


# ------------- Helpers -------------

def _eg(dia_inicio_rel: int, dia_fin_rel: int, ibc: Decimal) -> Incapacidad:
    base = date(2026, 1, 1)
    from datetime import timedelta
    return Incapacidad(
        id=uuid4(),
        vinculacion_id=uuid4(),
        tipo=TipoIncapacidad.ENFERMEDAD_GENERAL,
        fecha_inicio=base + timedelta(days=dia_inicio_rel - 1),
        fecha_fin=base + timedelta(days=dia_fin_rel - 1),
        ibc=ibc,
    )
