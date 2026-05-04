"""M08 — VacacionesService.

- CST art. 186 / Decreto 1045/1978: 15 días hábiles por año de servicio.
- Prescripción: 4 años (CST art. 27).
- LEGAL-05 no-regresión: recálculo no disminuye saldo.
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Iterable, Optional

from ...m02_motor.domain.arithmetic import round_ceiling_peso, to_decimal
from ..domain.exceptions import (
    NoRegresionSaldoError,
    SaldoInsuficienteError,
    VacacionesPrescritasError,
)
from ..domain.vacaciones import EstadoSolicitud, SaldoVacaciones, SolicitudVacaciones

DIAS_POR_AÑO = 15
AÑOS_PRESCRIPCION = 4
DIAS_POR_AÑO_DEC = Decimal(DIAS_POR_AÑO)
DIAS_AÑO_CAL = Decimal("360")  # convención comercial CST (año = 12×30)


class VacacionesService:
    # ----- Causación -----
    def calcular_dias_causados(
        self, fecha_ingreso: date, fecha_corte: date
    ) -> Decimal:
        if fecha_corte <= fecha_ingreso:
            return Decimal("0")
        # Días 360: (y2-y1)*360 + (m2-m1)*30 + (d2-d1)
        y1, m1, d1 = fecha_ingreso.year, fecha_ingreso.month, min(fecha_ingreso.day, 30)
        y2, m2, d2 = fecha_corte.year, fecha_corte.month, min(fecha_corte.day, 30)
        dias_360 = Decimal((y2 - y1) * 360 + (m2 - m1) * 30 + (d2 - d1))
        causados = (dias_360 * DIAS_POR_AÑO_DEC) / DIAS_AÑO_CAL
        return causados.quantize(Decimal("0.01"))

    # ----- Días hábiles -----
    def contar_dias_habiles(
        self, inicio: date, fin: date, festivos: Optional[Iterable[date]] = None
    ) -> int:
        fset = set(festivos or [])
        if fin < inicio:
            return 0
        count = 0
        d = inicio
        while d <= fin:
            if d.weekday() < 5 and d not in fset:  # 0..4 lun-vie
                count += 1
            d += timedelta(days=1)
        return count

    # ----- Solicitud -----
    def crear_solicitud(
        self,
        saldo: SaldoVacaciones,
        fecha_inicio: date,
        fecha_fin: date,
        fecha_pago: date,
        festivos: Optional[Iterable[date]] = None,
    ) -> SolicitudVacaciones:
        habiles = self.contar_dias_habiles(fecha_inicio, fecha_fin, festivos)
        if habiles <= 0:
            raise ValueError("dias_habiles debe ser mayor a 0")
        return SolicitudVacaciones(
            vinculacion_id=saldo.vinculacion_id,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            fecha_pago=fecha_pago,
            dias_habiles=habiles,
        )

    def aprobar(
        self, saldo: SaldoVacaciones, solicitud: SolicitudVacaciones
    ) -> None:
        if Decimal(solicitud.dias_habiles) > saldo.dias_disponibles:
            raise SaldoInsuficienteError(
                f"solicita {solicitud.dias_habiles} días; saldo {saldo.dias_disponibles}"
            )
        saldo.dias_disponibles -= Decimal(solicitud.dias_habiles)
        solicitud.estado = EstadoSolicitud.APROBADA

    # ----- LEGAL-05 -----
    def actualizar_saldo_por_recalculo(
        self, saldo: SaldoVacaciones, nuevo_total: Decimal
    ) -> None:
        nuevo = to_decimal(nuevo_total)
        if nuevo < saldo.dias_disponibles:
            raise NoRegresionSaldoError(
                f"LEGAL-05: nuevo saldo {nuevo} < actual {saldo.dias_disponibles}"
            )
        saldo.dias_disponibles = nuevo

    # ----- Prescripción -----
    def verificar_prescripcion(
        self, fecha_causacion: date, fecha_corte: date
    ) -> None:
        limite = date(
            fecha_causacion.year + AÑOS_PRESCRIPCION,
            fecha_causacion.month,
            fecha_causacion.day,
        )
        if fecha_corte > limite:
            raise VacacionesPrescritasError(
                f"causadas {fecha_causacion}; límite {limite}; corte {fecha_corte}"
            )

    # ----- Liquidación en dinero -----
    def liquidar_dinero(
        self, dias_causados: Decimal, salario_base: Decimal
    ) -> Decimal:
        dias = to_decimal(dias_causados)
        sal = to_decimal(salario_base)
        # Decreto 1045: salario / 30 * días calendario equivalentes.
        # 15 hábiles ≈ 21 calendario → factor 1.4 sobre los días hábiles causados.
        dias_cal = dias * Decimal("1.4")
        valor = (sal / Decimal("30")) * dias_cal
        return round_ceiling_peso(valor)
