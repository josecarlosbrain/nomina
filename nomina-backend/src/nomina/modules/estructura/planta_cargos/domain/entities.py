"""Planta de Cargos — domain entities."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID

class NaturalezaEmpleo(str, Enum):
    CARRERA_ADMIN = "carrera_admin"
    LIBRE_NOMBRAMIENTO = "libre_nombramiento"
    PROVISIONAL = "provisional"
    TEMPORAL = "temporal"

@dataclass
class GradoSalarial:
    id: UUID
    tenant_id: UUID
    nivel: str
    grado: str
    denominacion: str
    asignacion_basica: Decimal
    vigencia_desde: date

@dataclass
class ClasificacionEmpleo:
    id: UUID
    codigo: str
    nombre: str
    naturaleza: NaturalezaEmpleo

@dataclass
class NomenclaturaDafp:
    id: UUID
    tenant_id: UUID
    codigo: str
    denominacion: str
    nivel: Optional[str] = None

@dataclass(frozen=True)
class PlantaGlobalItem:
    clasificacion: str
    total_cargos: int
    ocupados: int
    vacantes: int

@dataclass(frozen=True)
class CargoVacante:
    cargo_id: UUID
    nombre_cargo: str
    dependencia: Optional[str]
    clasificacion: Optional[str]
