"""Organigrama — domain entities."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from uuid import UUID

class NivelDependencia(str, Enum):
    DESPACHO = "despacho"
    SECRETARIA = "secretaria"
    SUBSECRETARIA = "subsecretaria"
    DIRECCION = "direccion"
    SUBDIRECCION = "subdireccion"
    GRUPO = "grupo"

@dataclass
class Dependencia:
    id: UUID
    tenant_id: UUID
    nombre: str
    codigo: str
    nivel: NivelDependencia
    parent_id: Optional[UUID] = None
    sigla: Optional[str] = None
    tipo: Optional[str] = None
    centro_costo_id: Optional[UUID] = None
    sede_id: Optional[UUID] = None
    responsable_vinc_id: Optional[UUID] = None
    estado: str = "activo"
    orden: int = 0

@dataclass
class DependenciaArbol:
    dependencia: Dependencia
    hijos: list[DependenciaArbol] = field(default_factory=list)

def construir_arbol(deps: list[Dependencia]) -> list[DependenciaArbol]:
    """Construye árbol jerárquico desde lista plana."""
    nodes = {d.id: DependenciaArbol(dependencia=d) for d in deps}
    roots = []
    for d in deps:
        node = nodes[d.id]
        if d.parent_id and d.parent_id in nodes:
            nodes[d.parent_id].hijos.append(node)
        else:
            roots.append(node)
    return roots
