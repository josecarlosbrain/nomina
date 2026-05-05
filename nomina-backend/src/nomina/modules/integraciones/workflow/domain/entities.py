"""Workflow Configurable — domain entities."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID


@dataclass
class WorkflowEstado:
    nombre: str
    es_inicial: bool = False
    es_final: bool = False


@dataclass
class WorkflowTransicion:
    desde: str
    hacia: str
    condicion: Optional[str] = None
    responsable_rol: Optional[str] = None


@dataclass
class WorkflowDefinicion:
    id: UUID
    tenant_id: UUID
    nombre: str
    entidad_tipo: str  # "situacion_admin", "convocatoria", "evaluacion", etc.
    estados: list[WorkflowEstado] = field(default_factory=list)
    transiciones: list[WorkflowTransicion] = field(default_factory=list)

    def validar(self) -> list[str]:
        errores = []
        iniciales = [e for e in self.estados if e.es_inicial]
        finales = [e for e in self.estados if e.es_final]
        if len(iniciales) != 1:
            errores.append("Debe haber exactamente un estado inicial")
        if not finales:
            errores.append("Debe haber al menos un estado final")
        nombres = {e.nombre for e in self.estados}
        for t in self.transiciones:
            if t.desde not in nombres:
                errores.append(f"Transición desde estado inexistente: {t.desde}")
            if t.hacia not in nombres:
                errores.append(f"Transición hacia estado inexistente: {t.hacia}")
        return errores


@dataclass
class WorkflowInstancia:
    id: UUID
    tenant_id: UUID
    definicion_id: UUID
    entidad_tipo: str
    entidad_id: UUID
    estado_actual: str
    historial: list[dict] = field(default_factory=list)
