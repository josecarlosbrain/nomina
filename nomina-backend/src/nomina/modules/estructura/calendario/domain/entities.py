"""Calendario Institucional — domain entities."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID


class AmbitoFestivo(str, Enum):
    NACIONAL = "nacional"
    LOCAL = "local"


class TipoEvento(str, Enum):
    FESTIVO = "festivo"
    JORNADA_ESPECIAL = "jornada_especial"
    CAPACITACION = "capacitacion"


@dataclass
class CalendarioFestivo:
    id: UUID
    tenant_id: UUID
    fecha: date
    nombre: str
    ambito: AmbitoFestivo
    anio: int
    sede_id: Optional[UUID] = None  # null = todas las sedes (nacional)
    activo: bool = True


@dataclass
class EventoInstitucional:
    id: UUID
    tenant_id: UUID
    nombre: str
    fecha: date
    tipo: TipoEvento
    descripcion: Optional[str] = None
    aplica_como_no_laborable: bool = False


# Festivos nacionales fijos colombianos (Ley 51 de 1983 + Ley Emiliani)
FESTIVOS_FIJOS = [
    (1, 1, "Año Nuevo"),
    (5, 1, "Día del Trabajo"),
    (7, 20, "Grito de Independencia"),
    (8, 7, "Batalla de Boyacá"),
    (12, 8, "Inmaculada Concepción"),
    (12, 25, "Navidad"),
]

# Festivos Ley Emiliani (se trasladan al lunes siguiente)
FESTIVOS_EMILIANI_BASE = [
    (1, 6, "Reyes Magos"),
    (3, 19, "San José"),
    (6, 29, "San Pedro y San Pablo"),
    (8, 15, "Asunción de la Virgen"),
    (10, 12, "Día de la Raza"),
    (11, 1, "Todos los Santos"),
    (11, 11, "Independencia de Cartagena"),
]


def es_festivo(fecha: date, festivos: list[CalendarioFestivo]) -> bool:
    return any(f.fecha == fecha and f.activo for f in festivos)


def dias_habiles_entre(
    fecha_desde: date, fecha_hasta: date, festivos: list[CalendarioFestivo],
) -> int:
    """Cuenta días hábiles (lun-vie) excluyendo festivos."""
    count = 0
    current = fecha_desde
    from datetime import timedelta
    while current <= fecha_hasta:
        if current.weekday() < 5 and not es_festivo(current, festivos):
            count += 1
        current += timedelta(days=1)
    return count
