"""Catálogo de Competencias — domain entities (compartido F5/F6)."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional
from uuid import UUID


class TipoCompetencia(str, Enum):
    COMUN = "comun"
    COMPORTAMENTAL = "comportamental"
    TECNICA = "tecnica"
    NIVEL_JERARQUICO = "nivel_jerarquico"
    AREA_FUNCIONAL = "area_funcional"


@dataclass
class Competencia:
    id: UUID
    tenant_id: UUID
    nombre: str
    descripcion: Optional[str]
    tipo: TipoCompetencia
    nivel_jerarquico: Optional[str] = None  # DIRECTIVO, PROFESIONAL, etc.
    activo: bool = True
