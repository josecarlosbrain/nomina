"""Sedes y Ubicaciones — domain entities."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional
from uuid import UUID


class TipoSede(str, Enum):
    PRINCIPAL = "principal"
    ADMINISTRATIVA = "administrativa"
    PUNTO_ATENCION = "punto_atencion"


@dataclass
class Sede:
    id: UUID
    tenant_id: UUID
    nombre: str
    tipo: TipoSede
    direccion: Optional[str] = None
    ciudad: Optional[str] = None
    departamento: Optional[str] = None
    telefono: Optional[str] = None
    centro_costo_id: Optional[UUID] = None
    activa: bool = True
