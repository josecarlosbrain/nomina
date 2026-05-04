"""M17 — Período de nómina: entidad y máquina de estados.

Estados: ABIERTO → PRE_NOMINA → APROBADO → CERRADO (sin retroceso).
"""
from __future__ import annotations

import calendar
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from .exceptions import PeriodoEstadoInvalidoError, PeriodoFechaInvalidaError


class EstadoPeriodo(str, Enum):
    ABIERTO = "ABIERTO"
    PRE_NOMINA = "PRE_NOMINA"
    APROBADO = "APROBADO"
    AUTORIZADA = "AUTORIZADA"
    CERRADO = "CERRADO"


class TipoPeriodo(str, Enum):
    MENSUAL = "MENSUAL"
    QUINCENAL = "QUINCENAL"


_TRANSICIONES = {
    EstadoPeriodo.ABIERTO: {EstadoPeriodo.PRE_NOMINA},
    EstadoPeriodo.PRE_NOMINA: {EstadoPeriodo.APROBADO, EstadoPeriodo.ABIERTO},
    EstadoPeriodo.APROBADO: {EstadoPeriodo.AUTORIZADA},
    EstadoPeriodo.AUTORIZADA: {EstadoPeriodo.CERRADO},
    EstadoPeriodo.CERRADO: set(),
}


@dataclass
class Periodo:
    id: UUID
    tenant_id: UUID
    tipo_nomina_id: UUID
    tipo: TipoPeriodo
    fecha_inicio: date
    fecha_fin: date
    estado: EstadoPeriodo = EstadoPeriodo.ABIERTO
    autorizado_por: Optional[UUID] = None
    autorizado_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.fecha_fin < self.fecha_inicio:
            raise PeriodoFechaInvalidaError(
                f"fecha_fin {self.fecha_fin} < fecha_inicio {self.fecha_inicio}"
            )
        self._validar_rango_fechas()

    def _validar_rango_fechas(self) -> None:
        """Valida que las fechas correspondan al tipo de período.

        - MENSUAL: del 1 al último día del mes.
        - QUINCENAL: del 1 al 15 o del 16 al último día del mes.
        """
        ini, fin = self.fecha_inicio, self.fecha_fin
        _, ultimo_dia = calendar.monthrange(ini.year, ini.month)

        if self.tipo == TipoPeriodo.MENSUAL:
            if ini.day != 1:
                raise PeriodoFechaInvalidaError(
                    f"Período mensual debe iniciar el día 1, recibido {ini}"
                )
            if fin != date(ini.year, ini.month, ultimo_dia):
                raise PeriodoFechaInvalidaError(
                    f"Período mensual debe terminar el último día del mes ({ultimo_dia}), recibido {fin}"
                )

        elif self.tipo == TipoPeriodo.QUINCENAL:
            if ini.day == 1:
                # Primera quincena: 1–15
                if fin != date(ini.year, ini.month, 15):
                    raise PeriodoFechaInvalidaError(
                        f"Primera quincena debe ir del 1 al 15, recibido {ini} – {fin}"
                    )
            elif ini.day == 16:
                # Segunda quincena: 16–último día
                if fin != date(ini.year, ini.month, ultimo_dia):
                    raise PeriodoFechaInvalidaError(
                        f"Segunda quincena debe ir del 16 al {ultimo_dia}, recibido {ini} – {fin}"
                    )
            else:
                raise PeriodoFechaInvalidaError(
                    f"Período quincenal debe iniciar el día 1 o 16, recibido {ini}"
                )

    def _transicionar(self, destino: EstadoPeriodo) -> None:
        if destino not in _TRANSICIONES[self.estado]:
            raise PeriodoEstadoInvalidoError(
                f"Transición inválida {self.estado.value} → {destino.value}"
            )
        self.estado = destino

    def marcar_pre_nomina(self) -> None:
        self._transicionar(EstadoPeriodo.PRE_NOMINA)

    def aprobar(self) -> None:
        self._transicionar(EstadoPeriodo.APROBADO)

    def autorizar(self) -> None:
        self._transicionar(EstadoPeriodo.AUTORIZADA)

    def cerrar(self) -> None:
        self._transicionar(EstadoPeriodo.CERRADO)
