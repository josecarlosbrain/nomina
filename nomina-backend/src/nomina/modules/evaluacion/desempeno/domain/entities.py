"""Evaluación de Desempeño — domain entities."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import Enum
from typing import Optional
from uuid import UUID


class EstadoPeriodoEval(str, Enum):
    CONFIGURACION = "configuracion"
    CONCERTACION = "concertacion"
    SEGUIMIENTO = "seguimiento"
    CALIFICACION = "calificacion"
    CERRADO = "cerrado"


_TRANSICIONES_PERIODO: dict[EstadoPeriodoEval, set[EstadoPeriodoEval]] = {
    EstadoPeriodoEval.CONFIGURACION: {EstadoPeriodoEval.CONCERTACION},
    EstadoPeriodoEval.CONCERTACION: {EstadoPeriodoEval.SEGUIMIENTO},
    EstadoPeriodoEval.SEGUIMIENTO: {EstadoPeriodoEval.CALIFICACION},
    EstadoPeriodoEval.CALIFICACION: {EstadoPeriodoEval.CERRADO},
    EstadoPeriodoEval.CERRADO: set(),
}


class TransicionPeriodoError(Exception):
    pass


class PesosInvalidosError(Exception):
    pass


@dataclass
class EscalaCalificacion:
    id: UUID
    periodo_id: UUID
    nombre: str       # "Sobresaliente", "Satisfactorio", "No satisfactorio"
    rango_min: Decimal
    rango_max: Decimal


@dataclass
class PeriodoEvaluacion:
    id: UUID
    tenant_id: UUID
    nombre: str
    fecha_inicio: date
    fecha_fin: date
    estado: EstadoPeriodoEval = EstadoPeriodoEval.CONFIGURACION
    peso_compromisos: Decimal = Decimal("70")
    peso_competencias: Decimal = Decimal("30")
    escalas: list[EscalaCalificacion] = field(default_factory=list)

    def __post_init__(self):
        if self.fecha_fin <= self.fecha_inicio:
            raise ValueError("fecha_fin debe ser posterior a fecha_inicio")

    def cambiar_estado(self, nuevo: EstadoPeriodoEval) -> None:
        validos = _TRANSICIONES_PERIODO.get(self.estado, set())
        if nuevo not in validos:
            raise TransicionPeriodoError(
                f"Transición inválida: {self.estado.value} → {nuevo.value}"
            )
        if nuevo == EstadoPeriodoEval.CONCERTACION and not self.escalas:
            raise TransicionPeriodoError("No se puede concertar sin escalas configuradas")
        self.estado = nuevo

    def configurar_pesos(self, compromisos: Decimal, competencias: Decimal) -> None:
        if compromisos + competencias != Decimal("100"):
            raise PesosInvalidosError(f"Pesos deben sumar 100%, actual: {compromisos + competencias}%")
        self.peso_compromisos = compromisos
        self.peso_competencias = competencias

    def asignar_nivel(self, puntaje: Decimal) -> str:
        """Asigna nivel según escala. En límite entre dos → nivel superior."""
        for escala in sorted(self.escalas, key=lambda e: e.rango_min, reverse=True):
            if puntaje >= escala.rango_min:
                return escala.nombre
        return self.escalas[-1].nombre if self.escalas else "Sin escala"


@dataclass
class CompromisoLaboral:
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    vinculacion_id: UUID
    descripcion: str
    peso_porcentual: Decimal
    meta: str
    indicador: Optional[str] = None
    avance_porcentual: Optional[Decimal] = None
    observaciones_seguimiento: Optional[str] = None
    resultado_puntaje: Optional[Decimal] = None
    observaciones_resultado: Optional[str] = None


@dataclass
class EvidenciaCompromiso:
    id: UUID
    tenant_id: UUID
    compromiso_id: UUID
    descripcion: str
    adjunto_key: Optional[str] = None  # S3 key


@dataclass
class CompetenciaEvaluacion:
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    vinculacion_id: UUID
    competencia_id: UUID
    puntaje: Decimal
    observaciones: Optional[str] = None


@dataclass
class CalificacionDesempeno:
    id: UUID
    tenant_id: UUID
    periodo_id: UUID
    vinculacion_id: UUID
    puntaje_compromisos: Decimal
    puntaje_competencias: Decimal
    puntaje_total: Decimal
    nivel: str
    observaciones: Optional[str] = None
    evaluador_id: Optional[UUID] = None


def calcular_puntaje_total(
    compromisos: list[CompromisoLaboral],
    competencias_eval: list[CompetenciaEvaluacion],
    peso_compromisos: Decimal,
    peso_competencias: Decimal,
) -> tuple[Decimal, Decimal, Decimal]:
    """Calcula puntaje ponderado: (puntaje_comp, puntaje_compet, total)."""
    # Promedio ponderado de compromisos
    if compromisos:
        total_peso = sum(c.peso_porcentual for c in compromisos)
        if total_peso > 0:
            puntaje_comp = sum(
                (c.resultado_puntaje or Decimal("0")) * c.peso_porcentual / total_peso
                for c in compromisos
            )
        else:
            puntaje_comp = Decimal("0")
    else:
        puntaje_comp = Decimal("0")

    # Promedio simple de competencias
    if competencias_eval:
        puntaje_compet = sum(c.puntaje for c in competencias_eval) / len(competencias_eval)
    else:
        puntaje_compet = Decimal("0")

    # Total ponderado
    total = (puntaje_comp * peso_compromisos + puntaje_compet * peso_competencias) / Decimal("100")
    return (
        puntaje_comp.quantize(Decimal("0.01")),
        puntaje_compet.quantize(Decimal("0.01")),
        total.quantize(Decimal("0.01")),
    )
