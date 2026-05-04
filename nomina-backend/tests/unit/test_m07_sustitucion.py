"""M07 — Sustitución Pensional.

Marco normativo:
- Ley 100/93 art. 47 (modificado por Ley 797/2003): orden y requisitos de beneficiarios.
- Ley 100/93 art. 74: pensión de sobrevivientes.
- Convivencia mínima 5 años para cónyuge/compañero(a) permanente si el causante era pensionado.
- Hijos menores de 18 → 100%; hijos 18-25 estudiando → 100%; hijos inválidos sin edad límite.
- Concurrencia cónyuge + compañero(a): proporcional al tiempo de convivencia (Sent. C-1035/08).
- LEGAL-09 reutilizado: 12% salud a mesada sustituida.
- LEGAL-10 reutilizado: mesada 14 solo RPM pre-2011-07-31 y ≤3×SMLMV.
- "In dubio pro operario" (LEGAL-12 derivado): ante ambigüedad en convivencia, a favor
  del beneficiario con vínculo más reciente consolidado.
- Reparto entre múltiples beneficiarios suma exactamente a la mesada (sin pérdida por
  redondeo): último beneficiario absorbe el residuo.
"""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m07_sustitucion.domain.beneficiario import (
    Beneficiario,
    TipoBeneficiario,
)
from nomina.modules.m07_sustitucion.domain.exceptions import (
    BeneficiarioNoElegibleError,
    SustitucionSinBeneficiariosError,
)
from nomina.modules.m07_sustitucion.application.sustitucion_service import (
    SustitucionService,
    RepartoSustitucion,
)

SMLMV = Decimal("1423500")


@pytest.fixture
def svc():
    return SustitucionService()


def _conyuge(nombre="Conyuge", convivencia_anios=10, tiempo_conv_dias=365 * 10):
    return Beneficiario(
        id=uuid4(),
        nombre=nombre,
        tipo=TipoBeneficiario.CONYUGE,
        fecha_nacimiento=date(1970, 1, 1),
        convivencia_anios=convivencia_anios,
        tiempo_convivencia_dias=tiempo_conv_dias,
    )


def _hijo_menor(edad=10):
    return Beneficiario(
        id=uuid4(),
        nombre="Hijo",
        tipo=TipoBeneficiario.HIJO,
        fecha_nacimiento=date(date.today().year - edad, 1, 1),
    )


def _hijo_estudiante(edad=20, estudiando=True):
    return Beneficiario(
        id=uuid4(),
        nombre="HijoEstudiante",
        tipo=TipoBeneficiario.HIJO,
        fecha_nacimiento=date(date.today().year - edad, 1, 1),
        estudiando=estudiando,
    )


def _hijo_invalido(edad=30):
    return Beneficiario(
        id=uuid4(),
        nombre="HijoInvalido",
        tipo=TipoBeneficiario.HIJO,
        fecha_nacimiento=date(date.today().year - edad, 1, 1),
        invalidez=True,
    )


# ------------- Elegibilidad -------------

def test_conyuge_con_5_anios_convivencia_es_elegible(svc):
    assert svc.es_elegible(_conyuge(convivencia_anios=6), causante_pensionado=True)


def test_conyuge_menos_5_anios_no_elegible_si_causante_pensionado(svc):
    assert not svc.es_elegible(_conyuge(convivencia_anios=3), causante_pensionado=True)


def test_hijo_menor_18_elegible(svc):
    assert svc.es_elegible(_hijo_menor(edad=10), causante_pensionado=True)


def test_hijo_mayor_18_sin_estudiar_no_elegible(svc):
    h = _hijo_estudiante(edad=22, estudiando=False)
    assert not svc.es_elegible(h, causante_pensionado=True)


def test_hijo_18_25_estudiando_elegible(svc):
    assert svc.es_elegible(_hijo_estudiante(edad=22, estudiando=True), causante_pensionado=True)


def test_hijo_invalido_sin_limite_edad_elegible(svc):
    assert svc.es_elegible(_hijo_invalido(edad=45), causante_pensionado=True)


def test_hijo_mayor_25_estudiando_no_elegible(svc):
    assert not svc.es_elegible(_hijo_estudiante(edad=27, estudiando=True), causante_pensionado=True)


# ------------- Reparto -------------

def test_un_solo_beneficiario_recibe_100_pct(svc):
    mesada = Decimal("2000000")
    r = svc.calcular_reparto(mesada, [_conyuge()], causante_pensionado=True)
    assert len(r.asignaciones) == 1
    assert r.asignaciones[0].monto == mesada


def test_conyuge_mas_hijo_reparto_50_50(svc):
    mesada = Decimal("2000000")
    r = svc.calcular_reparto(
        mesada, [_conyuge(), _hijo_menor()], causante_pensionado=True
    )
    montos = sorted(a.monto for a in r.asignaciones)
    assert montos == [Decimal("1000000"), Decimal("1000000")]


def test_reparto_suma_exactamente_a_mesada(svc):
    """Sin pérdida por redondeo: último absorbe residuo."""
    mesada = Decimal("1000001")  # impar → reparto desigual
    r = svc.calcular_reparto(
        mesada, [_conyuge(), _hijo_menor()], causante_pensionado=True
    )
    total = sum((a.monto for a in r.asignaciones), Decimal("0"))
    assert total == mesada


def test_concurrencia_conyuge_companero_proporcional_a_convivencia(svc):
    """C-1035/08: cuando hay cónyuge y compañero(a) permanente simultáneos,
    reparto proporcional al tiempo de convivencia."""
    conyuge = Beneficiario(
        id=uuid4(), nombre="C", tipo=TipoBeneficiario.CONYUGE,
        fecha_nacimiento=date(1970, 1, 1),
        convivencia_anios=10, tiempo_convivencia_dias=3650,
    )
    companero = Beneficiario(
        id=uuid4(), nombre="P", tipo=TipoBeneficiario.COMPANERO,
        fecha_nacimiento=date(1975, 1, 1),
        convivencia_anios=5, tiempo_convivencia_dias=1825,
    )
    mesada = Decimal("3000000")
    r = svc.calcular_reparto(mesada, [conyuge, companero], causante_pensionado=True)
    # proporcional: 3650/(3650+1825) = 2/3 y 1/3
    asig_por_tipo = {a.beneficiario.tipo: a.monto for a in r.asignaciones}
    assert asig_por_tipo[TipoBeneficiario.CONYUGE] == Decimal("2000000")
    assert asig_por_tipo[TipoBeneficiario.COMPANERO] == Decimal("1000000")


def test_sin_beneficiarios_elegibles_lanza_error(svc):
    with pytest.raises(SustitucionSinBeneficiariosError):
        svc.calcular_reparto(
            Decimal("2000000"),
            [_hijo_estudiante(edad=22, estudiando=False)],
            causante_pensionado=True,
        )


# ------------- LEGAL-09 aporte salud 12% -------------

def test_aporte_salud_12_pct_sobre_mesada_sustituida_LEGAL_09(svc):
    asignaciones = svc.calcular_reparto(
        Decimal("2000000"), [_conyuge()], causante_pensionado=True
    ).asignaciones
    aporte = svc.calcular_aporte_salud(asignaciones[0])
    assert aporte == Decimal("240000")  # 2M * 0.12


# ------------- LEGAL-10 mesada 14 -------------

def test_mesada_14_aplica_si_RPM_pre_2011_y_menor_3_smlmv_LEGAL_10(svc):
    assert svc.aplica_mesada_14(
        regimen="RPM",
        fecha_reconocimiento=date(2010, 5, 1),
        mesada=SMLMV * 2,
        smlmv=SMLMV,
    )


def test_mesada_14_no_aplica_post_2011_LEGAL_10(svc):
    assert not svc.aplica_mesada_14(
        regimen="RPM",
        fecha_reconocimiento=date(2012, 1, 1),
        mesada=SMLMV * 2,
        smlmv=SMLMV,
    )


def test_mesada_14_no_aplica_si_mayor_3_smlmv_LEGAL_10(svc):
    assert not svc.aplica_mesada_14(
        regimen="RPM",
        fecha_reconocimiento=date(2010, 5, 1),
        mesada=SMLMV * 4,
        smlmv=SMLMV,
    )


def test_mesada_14_no_aplica_RAIS_LEGAL_10(svc):
    assert not svc.aplica_mesada_14(
        regimen="RAIS",
        fecha_reconocimiento=date(2010, 5, 1),
        mesada=SMLMV * 2,
        smlmv=SMLMV,
    )
