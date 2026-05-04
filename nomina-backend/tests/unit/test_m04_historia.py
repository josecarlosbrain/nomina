"""M04 — Historia Laboral: segmentos, bloque continuo más largo (fix bug), gap, dias()+1."""
from __future__ import annotations

from datetime import date
from uuid import uuid4

import pytest

from nomina.modules.m04_historia.application.historia_service import (
    HistoriaLaboralService,
)
from nomina.modules.m04_historia.domain.exceptions import (
    SegmentosSolapadosError,
)
from nomina.modules.m04_historia.domain.historia import (
    HistoriaLaboral,
    SegmentoHistoria,
    TipoSegmento,
)


def _seg(ini, fin=None, tipo=TipoSegmento.LABORADO):
    return SegmentoHistoria(
        id=uuid4(),
        tenant_id=uuid4(),
        vinculacion_id=uuid4(),
        tipo=tipo,
        fecha_inicio=ini,
        fecha_fin=fin,
        observacion="",
    )


# ---------------- Segmento.dias() +1 ----------------

def test_segmento_dias_inclusivo_mismo_dia():
    s = _seg(date(2026, 1, 1), date(2026, 1, 1))
    assert s.dias(hasta_fecha=None) == 1


def test_segmento_dias_enero_completo():
    """1 enero a 31 enero = 31 días (no 30 — fix del bug de cálculo)."""
    s = _seg(date(2026, 1, 1), date(2026, 1, 31))
    assert s.dias(hasta_fecha=None) == 31


def test_segmento_vigente_usa_fecha_corte():
    s = _seg(date(2026, 1, 1), None)
    assert s.dias(hasta_fecha=date(2026, 1, 10)) == 10


def test_segmento_fin_menor_que_inicio_rechaza():
    with pytest.raises(ValueError):
        _seg(date(2026, 2, 1), date(2026, 1, 31))


# ---------------- HistoriaLaboral invariantes ----------------

def test_historia_ordena_cronologicamente():
    s1 = _seg(date(2026, 3, 1), date(2026, 3, 31))
    s2 = _seg(date(2026, 1, 1), date(2026, 1, 31))
    s3 = _seg(date(2026, 2, 1), date(2026, 2, 28))
    h = HistoriaLaboral(segmentos=[s1, s2, s3])
    assert [s.fecha_inicio for s in h.segmentos] == [
        date(2026, 1, 1),
        date(2026, 2, 1),
        date(2026, 3, 1),
    ]


def test_historia_rechaza_solapamiento():
    s1 = _seg(date(2026, 1, 1), date(2026, 1, 20))
    s2 = _seg(date(2026, 1, 15), date(2026, 1, 31))
    with pytest.raises(SegmentosSolapadosError):
        HistoriaLaboral(segmentos=[s1, s2])


# ---------------- gap ----------------

def test_gap_entre_segmentos_consecutivos_sin_hueco():
    """31 enero → 1 febrero = gap 0 (continuos)."""
    svc = HistoriaLaboralService()
    s1 = _seg(date(2026, 1, 1), date(2026, 1, 31))
    s2 = _seg(date(2026, 2, 1), date(2026, 2, 28))
    assert svc.gap_dias(s1, s2) == 0


def test_gap_con_un_dia_de_hueco():
    """31 enero → 2 febrero = gap 1."""
    svc = HistoriaLaboralService()
    s1 = _seg(date(2026, 1, 1), date(2026, 1, 31))
    s2 = _seg(date(2026, 2, 2), date(2026, 2, 28))
    assert svc.gap_dias(s1, s2) == 1


def test_gap_con_hueco_de_varios_dias():
    svc = HistoriaLaboralService()
    s1 = _seg(date(2026, 1, 1), date(2026, 1, 10))
    s2 = _seg(date(2026, 1, 21), date(2026, 1, 31))
    assert svc.gap_dias(s1, s2) == 10


# ---------------- bloque continuo más largo (fix bug) ----------------

def test_bloque_continuo_unico_segmento():
    svc = HistoriaLaboralService()
    s = _seg(date(2026, 1, 1), date(2026, 1, 31))
    h = HistoriaLaboral(segmentos=[s])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2026, 12, 31))
    assert bloque.dias == 31
    assert bloque.inicio == date(2026, 1, 1)
    assert bloque.fin == date(2026, 1, 31)


def test_bloque_continuo_segmentos_pegados():
    """Dos segmentos contiguos (31-ene → 1-feb) = un solo bloque de 59 días."""
    svc = HistoriaLaboralService()
    s1 = _seg(date(2026, 1, 1), date(2026, 1, 31))
    s2 = _seg(date(2026, 2, 1), date(2026, 2, 28))
    h = HistoriaLaboral(segmentos=[s1, s2])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2026, 12, 31))
    assert bloque.dias == 59
    assert bloque.inicio == date(2026, 1, 1)
    assert bloque.fin == date(2026, 2, 28)


def test_bloque_continuo_elige_el_MAS_LARGO_no_el_ultimo_FIX_BUG():
    """BUG FIX: el algoritmo previo devolvía el último bloque.
    Aquí el bloque más largo es el primero (90 días), no el último (10 días)."""
    svc = HistoriaLaboralService()
    # Bloque A: 2024-01-01 a 2024-03-31 = 91 días (en un solo segmento)
    a = _seg(date(2024, 1, 1), date(2024, 3, 31))
    # Gap de meses
    # Bloque B: 2025-06-01 a 2025-06-10 = 10 días
    b = _seg(date(2025, 6, 1), date(2025, 6, 10))
    h = HistoriaLaboral(segmentos=[a, b])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2026, 1, 1))
    assert bloque.dias == 91
    assert bloque.inicio == date(2024, 1, 1)
    assert bloque.fin == date(2024, 3, 31)


def test_bloque_continuo_varios_segmentos_con_gaps():
    svc = HistoriaLaboralService()
    # Bloque 1: 2024-01 a 2024-02 (contiguo) = 31+29 = 60 días
    a1 = _seg(date(2024, 1, 1), date(2024, 1, 31))
    a2 = _seg(date(2024, 2, 1), date(2024, 2, 29))  # 2024 bisiesto
    # Gap
    # Bloque 2: 2024-06 a 2024-08 (contiguo) = 30+31+31 = 92 días
    b1 = _seg(date(2024, 6, 1), date(2024, 6, 30))
    b2 = _seg(date(2024, 7, 1), date(2024, 7, 31))
    b3 = _seg(date(2024, 8, 1), date(2024, 8, 31))
    # Gap
    # Bloque 3: 2025-01 = 31 días
    c = _seg(date(2025, 1, 1), date(2025, 1, 31))
    h = HistoriaLaboral(segmentos=[a1, a2, b1, b2, b3, c])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2025, 12, 31))
    assert bloque.dias == 92
    assert bloque.inicio == date(2024, 6, 1)
    assert bloque.fin == date(2024, 8, 31)


def test_bloque_continuo_empate_elige_el_ultimo():
    """En empate, se prefiere el más reciente (in dubio pro operario)."""
    svc = HistoriaLaboralService()
    a = _seg(date(2024, 1, 1), date(2024, 1, 10))  # 10 días
    b = _seg(date(2025, 1, 1), date(2025, 1, 10))  # 10 días
    h = HistoriaLaboral(segmentos=[a, b])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2026, 1, 1))
    assert bloque.dias == 10
    assert bloque.inicio == date(2025, 1, 1)


def test_bloque_continuo_excluye_licencias_no_remuneradas():
    """Licencias NO remuneradas NO cuentan como laborado, interrumpen el bloque."""
    svc = HistoriaLaboralService()
    s1 = _seg(date(2024, 1, 1), date(2024, 1, 31), tipo=TipoSegmento.LABORADO)
    lic = _seg(date(2024, 2, 1), date(2024, 2, 28), tipo=TipoSegmento.LICENCIA_NO_REMUNERADA)
    s2 = _seg(date(2024, 3, 1), date(2024, 3, 31), tipo=TipoSegmento.LABORADO)
    h = HistoriaLaboral(segmentos=[s1, lic, s2])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2024, 12, 31))
    assert bloque.dias == 31
    assert bloque.inicio in (date(2024, 1, 1), date(2024, 3, 1))


def test_bloque_continuo_incluye_vacaciones_e_incapacidades():
    """Vacaciones e incapacidades remuneradas NO interrumpen continuidad."""
    svc = HistoriaLaboralService()
    s1 = _seg(date(2024, 1, 1), date(2024, 1, 31), tipo=TipoSegmento.LABORADO)
    vac = _seg(date(2024, 2, 1), date(2024, 2, 15), tipo=TipoSegmento.VACACIONES)
    inc = _seg(date(2024, 2, 16), date(2024, 2, 29), tipo=TipoSegmento.INCAPACIDAD)
    s2 = _seg(date(2024, 3, 1), date(2024, 3, 31), tipo=TipoSegmento.LABORADO)
    h = HistoriaLaboral(segmentos=[s1, vac, inc, s2])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2024, 12, 31))
    # 31 + 15 + 14 + 31 = 91
    assert bloque.dias == 91
    assert bloque.inicio == date(2024, 1, 1)
    assert bloque.fin == date(2024, 3, 31)


def test_bloque_continuo_segmento_vigente_cierra_en_fecha_corte():
    svc = HistoriaLaboralService()
    s = _seg(date(2026, 1, 1), None, tipo=TipoSegmento.LABORADO)
    h = HistoriaLaboral(segmentos=[s])
    bloque = svc.bloque_continuo_mas_largo(h, hasta_fecha=date(2026, 1, 10))
    assert bloque.dias == 10
    assert bloque.fin == date(2026, 1, 10)


# ---------------- dias_laborados_totales (sanity) ----------------

def test_dias_laborados_totales_solo_suma_laborado_vac_inc():
    svc = HistoriaLaboralService()
    s1 = _seg(date(2024, 1, 1), date(2024, 1, 10), tipo=TipoSegmento.LABORADO)    # 10
    v = _seg(date(2024, 1, 11), date(2024, 1, 20), tipo=TipoSegmento.VACACIONES)  # 10
    lnr = _seg(date(2024, 2, 1), date(2024, 2, 10), tipo=TipoSegmento.LICENCIA_NO_REMUNERADA)  # excluido
    h = HistoriaLaboral(segmentos=[s1, v, lnr])
    assert svc.dias_computables_totales(h, hasta_fecha=date(2024, 12, 31)) == 20
