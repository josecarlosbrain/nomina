"""Proceso de Selección — domain entities."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID


class EstadoConvocatoria(str, Enum):
    ABIERTA = "abierta"
    INSCRIPCION = "inscripcion"
    EVALUACION = "evaluacion"
    SELECCION = "seleccion"
    CERRADA = "cerrada"
    CERRADA_DESIERTA = "cerrada_desierta"


_TRANSICIONES_CONV: dict[EstadoConvocatoria, set[EstadoConvocatoria]] = {
    EstadoConvocatoria.ABIERTA: {EstadoConvocatoria.INSCRIPCION},
    EstadoConvocatoria.INSCRIPCION: {EstadoConvocatoria.EVALUACION},
    EstadoConvocatoria.EVALUACION: {EstadoConvocatoria.SELECCION},
    EstadoConvocatoria.SELECCION: {EstadoConvocatoria.CERRADA, EstadoConvocatoria.CERRADA_DESIERTA},
    EstadoConvocatoria.CERRADA: set(),
    EstadoConvocatoria.CERRADA_DESIERTA: set(),
}


class TransicionConvocatoriaError(Exception):
    pass


@dataclass
class Convocatoria:
    id: UUID
    tenant_id: UUID
    cargo_id: UUID
    dependencia_id: Optional[UUID]
    requisitos_texto: Optional[str]
    fecha_apertura: date
    fecha_cierre: date
    estado: EstadoConvocatoria = EstadoConvocatoria.ABIERTA

    def __post_init__(self):
        if self.fecha_cierre < self.fecha_apertura:
            raise ValueError("fecha_cierre anterior a fecha_apertura")

    def cambiar_estado(self, nuevo: EstadoConvocatoria) -> None:
        validos = _TRANSICIONES_CONV.get(self.estado, set())
        if nuevo not in validos:
            raise TransicionConvocatoriaError(
                f"Transición inválida: {self.estado.value} → {nuevo.value}"
            )
        self.estado = nuevo


@dataclass
class Postulante:
    id: UUID
    tenant_id: UUID
    convocatoria_id: UUID
    cedula: str
    nombres: str
    apellidos: str
    email: Optional[str]
    telefono: Optional[str]
    es_interno: bool = False
    seleccionado: bool = False


@dataclass
class CriterioEvaluacion:
    id: UUID
    tenant_id: UUID
    convocatoria_id: UUID
    nombre: str
    peso_porcentual: Decimal
    puntaje_maximo: Decimal


@dataclass
class EvaluacionPostulante:
    id: UUID
    tenant_id: UUID
    postulante_id: UUID
    criterio_id: UUID
    puntaje: Decimal
    observaciones: Optional[str] = None


@dataclass(frozen=True)
class RankingPostulante:
    postulante_id: UUID
    nombres: str
    apellidos: str
    puntaje_total: Decimal
    posicion: int
