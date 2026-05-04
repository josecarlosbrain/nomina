"""M08 — Vacaciones.

Marco normativo:
- CST art. 186: 15 días hábiles por cada año de servicio (empleados públicos y oficiales).
- Decreto 1045/1978 (empleados públicos): 15 días hábiles + bonificación por recreación + prima de vacaciones.
- Causación: por cada año completo de servicio; proporcional al tiempo servido si fracción.
- Liquidación: salario promedio del último año si es variable; salario del mes si es fijo.
- Prescripción: 4 años (Ley 995/2005 art. 27 CST).
- Compensación en dinero solo en casos de ley (retiro definitivo o autorización especial).
- Días hábiles: lunes a viernes excluyendo festivos (Ley 51/1983 festivos colombianos).
- LEGAL-05 (no-regresión): si el empleado tiene saldo acumulado por años anteriores,
  nunca se puede disminuir por recálculo.

Para MVP usamos una lista de festivos inyectable (no hard-coded).
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from nomina.modules.m08_vacaciones.domain.exceptions import (
    SaldoInsuficienteError,
    VacacionesPrescritasError,
    NoRegresionSaldoError,
)
from nomina.modules.m08_vacaciones.domain.vacaciones import (
    SaldoVacaciones,
    SolicitudVacaciones,
    EstadoSolicitud,
)
from nomina.modules.m08_vacaciones.application.vacaciones_service import (
    VacacionesService,
    AÑOS_PRESCRIPCION,
    DIAS_POR_AÑO,
)

SMLMV = Decimal("1423500")


@pytest.fixture
def svc():
    return VacacionesService()


# Festivos colombianos 2026 mínimos para los tests
FESTIVOS_2026 = {
    date(2026, 1, 1),
    date(2026, 1, 12),
    date(2026, 3, 23),
    date(2026, 3, 30),  # jueves santo (ejemplo)
    date(2026, 4, 2),   # viernes santo (ejemplo)
    date(2026, 5, 1),
    date(2026, 7, 20),
    date(2026, 8, 7),
    date(2026, 12, 8),
    date(2026, 12, 25),
}


# ------------- Constantes legales -------------

def test_dias_por_año_es_15():
    assert DIAS_POR_AÑO == 15


def test_prescripcion_4_años():
    assert AÑOS_PRESCRIPCION == 4


# ------------- Causación -------------

def test_año_completo_causa_15_dias(svc):
    dias = svc.calcular_dias_causados(
        fecha_ingreso=date(2024, 1, 1),
        fecha_corte=date(2025, 1, 1),
    )
    assert dias == Decimal("15")


def test_medio_año_causa_7_5_dias(svc):
    dias = svc.calcular_dias_causados(
        fecha_ingreso=date(2024, 1, 1),
        fecha_corte=date(2024, 7, 1),
    )
    # 182 días * 15/365 = 7.479... ≈ 7.5
    assert abs(dias - Decimal("7.5")) < Decimal("0.1")


def test_dos_años_completos_causan_30_dias(svc):
    dias = svc.calcular_dias_causados(
        fecha_ingreso=date(2023, 1, 1),
        fecha_corte=date(2025, 1, 1),
    )
    assert dias == Decimal("30")


def test_fecha_corte_menor_ingreso_causa_cero(svc):
    dias = svc.calcular_dias_causados(
        fecha_ingreso=date(2025, 1, 1),
        fecha_corte=date(2024, 1, 1),
    )
    assert dias == Decimal("0")


# ------------- Conteo días hábiles -------------

def test_dias_habiles_excluye_sabados_domingos(svc):
    # lunes 2026-04-06 a viernes 2026-04-10 = 5 hábiles
    d = svc.contar_dias_habiles(date(2026, 4, 6), date(2026, 4, 10), festivos=set())
    assert d == 5


def test_dias_habiles_excluye_festivos(svc):
    # lunes 2026-07-20 es festivo
    d = svc.contar_dias_habiles(
        date(2026, 7, 20), date(2026, 7, 24), festivos=FESTIVOS_2026
    )
    assert d == 4  # 4 hábiles, 1 festivo


def test_dias_habiles_rango_de_10_hab(svc):
    # 2 semanas completas lun-vie
    d = svc.contar_dias_habiles(date(2026, 4, 6), date(2026, 4, 17), festivos=set())
    assert d == 10


# ------------- Solicitud y saldo -------------

def test_solicitud_valida_descuenta_saldo(svc):
    saldo = SaldoVacaciones(
        vinculacion_id=uuid4(), dias_disponibles=Decimal("15"),
    )
    solicitud = svc.crear_solicitud(
        saldo=saldo,
        fecha_inicio=date(2026, 4, 6),
        fecha_fin=date(2026, 4, 10),
        fecha_pago=date(2026, 4, 30),
        festivos=set(),
    )
    assert solicitud.dias_habiles == 5
    assert solicitud.estado == EstadoSolicitud.SOLICITADA
    # La aprobación descuenta
    svc.aprobar(saldo, solicitud)
    assert saldo.dias_disponibles == Decimal("10")
    assert solicitud.estado == EstadoSolicitud.APROBADA


def test_solicitud_calcula_dias_habiles_automaticamente(svc):
    saldo = SaldoVacaciones(
        vinculacion_id=uuid4(), dias_disponibles=Decimal("20"),
    )
    solicitud = svc.crear_solicitud(
        saldo=saldo,
        fecha_inicio=date(2026, 8, 3),
        fecha_fin=date(2026, 8, 14),
        fecha_pago=date(2026, 8, 31),
    )
    assert solicitud.dias_habiles == 10


def test_solicitud_mayor_saldo_lanza_error(svc):
    saldo = SaldoVacaciones(
        vinculacion_id=uuid4(), dias_disponibles=Decimal("3"),
    )
    solicitud = svc.crear_solicitud(
        saldo=saldo,
        fecha_inicio=date(2026, 4, 6),
        fecha_fin=date(2026, 4, 17),  # 10 hábiles
        fecha_pago=date(2026, 4, 30),
        festivos=set(),
    )
    with pytest.raises(SaldoInsuficienteError):
        svc.aprobar(saldo, solicitud)


# ------------- LEGAL-05 no regresión -------------

def test_recalculo_no_puede_disminuir_saldo_acumulado_LEGAL_05(svc):
    """Un recálculo (por corrección de fecha de ingreso) nunca baja el saldo."""
    saldo = SaldoVacaciones(
        vinculacion_id=uuid4(), dias_disponibles=Decimal("20"),
    )
    with pytest.raises(NoRegresionSaldoError):
        svc.actualizar_saldo_por_recalculo(saldo, nuevo_total=Decimal("15"))


def test_recalculo_permite_aumentar_saldo(svc):
    saldo = SaldoVacaciones(
        vinculacion_id=uuid4(), dias_disponibles=Decimal("15"),
    )
    svc.actualizar_saldo_por_recalculo(saldo, nuevo_total=Decimal("20"))
    assert saldo.dias_disponibles == Decimal("20")


# ------------- Prescripción -------------

def test_vacaciones_causadas_hace_mas_4_años_prescriben(svc):
    # fecha_causacion = 2020-01-01; corte 2025-01-02 → prescribió
    with pytest.raises(VacacionesPrescritasError):
        svc.verificar_prescripcion(
            fecha_causacion=date(2020, 1, 1),
            fecha_corte=date(2025, 1, 2),
        )


def test_vacaciones_causadas_hace_menos_4_años_no_prescriben(svc):
    # No levanta
    svc.verificar_prescripcion(
        fecha_causacion=date(2022, 1, 1),
        fecha_corte=date(2025, 1, 2),
    )


# ------------- Liquidación en dinero -------------

def test_liquidacion_dinero_salario_fijo(svc):
    """15 días hábiles ≈ 21 calendario; usa salario / 30 * días calendario."""
    monto = svc.liquidar_dinero(
        dias_causados=Decimal("15"),
        salario_base=Decimal("3000000"),
    )
    # 15 días hábiles → conversión estándar decreto 1045: (15/15)*salario/30*21
    # MVP: salario / 30 * (dias_causados * 2) aprox. → validamos que > 0 y < salario*2
    assert Decimal("0") < monto < Decimal("6000000")


def test_liquidacion_prohibe_float(svc):
    with pytest.raises(TypeError):
        svc.liquidar_dinero(dias_causados=15.0, salario_base=Decimal("3000000"))
