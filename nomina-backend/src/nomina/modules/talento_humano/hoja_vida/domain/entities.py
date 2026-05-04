"""Hoja de Vida — domain entities, value objects, enums."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4


# ── Enums ──────────────────────────────────────────────────────────────

class Modalidad(str, Enum):
    PRESENCIAL = "presencial"
    VIRTUAL = "virtual"
    DISTANCIA = "distancia"


class TipoExperiencia(str, Enum):
    PUBLICA = "publica"
    PRIVADA = "privada"
    INDEPENDIENTE = "independiente"


class NivelDominio(str, Enum):
    BASICO = "basico"
    INTERMEDIO = "intermedio"
    AVANZADO = "avanzado"
    EXPERTO = "experto"


class EstadoCumplimiento(str, Enum):
    CUMPLE = "cumple"
    PARCIAL = "parcial"
    NO_CUMPLE = "no_cumple"
    REQUISITOS_NO_DEFINIDOS = "requisitos_no_definidos"


# ── Entities ───────────────────────────────────────────────────────────

@dataclass
class NivelEducativo:
    id: UUID
    tenant_id: UUID
    nombre: str
    orden: int
    activo: bool = True


@dataclass
class FormacionAcademica:
    id: UUID
    tenant_id: UUID
    persona_id: UUID
    titulo: str
    institucion: str
    nivel_educativo_id: UUID
    fecha_grado: Optional[date] = None
    snies: Optional[str] = None
    modalidad: Optional[Modalidad] = None
    duracion_semestres: Optional[int] = None
    pais: str = "Colombia"
    adjunto_diploma_key: Optional[str] = None
    en_curso: bool = False

    def __post_init__(self):
        if self.fecha_grado is None or self.fecha_grado > date.today():
            self.en_curso = True


@dataclass
class ExperienciaLaboral:
    id: UUID
    tenant_id: UUID
    persona_id: UUID
    cargo: str
    entidad: str
    tipo: TipoExperiencia
    fecha_desde: date
    fecha_hasta: Optional[date] = None
    funciones: Optional[str] = None
    es_actual: bool = False

    def __post_init__(self):
        if self.fecha_hasta is None:
            self.es_actual = True
        elif self.fecha_hasta <= self.fecha_desde:
            raise ValueError(
                f"fecha_hasta ({self.fecha_hasta}) debe ser posterior a "
                f"fecha_desde ({self.fecha_desde})"
            )

    def meses_experiencia(self) -> int:
        fin = self.fecha_hasta or date.today()
        return (fin.year - self.fecha_desde.year) * 12 + (fin.month - self.fecha_desde.month)


@dataclass
class TarjetaProfesional:
    id: UUID
    tenant_id: UUID
    persona_id: UUID
    numero: str
    entidad_expedidora: str
    fecha_expedicion: date
    vigencia_hasta: Optional[date] = None

    @property
    def vencida(self) -> bool:
        return self.vigencia_hasta is not None and self.vigencia_hasta < date.today()


@dataclass
class CompetenciaEmpleado:
    id: UUID
    tenant_id: UUID
    persona_id: UUID
    competencia_id: UUID
    nivel_dominio: NivelDominio
    certificacion_asociada_id: Optional[UUID] = None


@dataclass
class CertificacionEmpleado:
    id: UUID
    tenant_id: UUID
    persona_id: UUID
    nombre: str
    entidad_certificadora: str
    fecha_obtencion: date
    vigencia_hasta: Optional[date] = None
    adjunto_key: Optional[str] = None

    @property
    def vencida(self) -> bool:
        return self.vigencia_hasta is not None and self.vigencia_hasta < date.today()


# ── Value Objects ──────────────────────────────────────────────────────

@dataclass(frozen=True)
class BrechaCumplimiento:
    tipo: str  # "educacion" | "experiencia"
    requerido: str
    actual: str
    detalle: str


@dataclass(frozen=True)
class EquivalenciaAplicada:
    descripcion: str
    resultado: str


@dataclass(frozen=True)
class ResultadoCumplimiento:
    estado: EstadoCumplimiento
    brechas: list[BrechaCumplimiento] = field(default_factory=list)
    equivalencias_aplicadas: list[EquivalenciaAplicada] = field(default_factory=list)


@dataclass(frozen=True)
class HojaVidaCompleta:
    persona_id: UUID
    nombres: str
    apellidos: str
    cedula: str
    foto_url: Optional[str]
    formacion: list[FormacionAcademica]
    experiencia: list[ExperienciaLaboral]
    tarjeta_profesional: Optional[TarjetaProfesional]
    competencias: list[CompetenciaEmpleado]
    certificaciones: list[CertificacionEmpleado]
    total_meses_experiencia: int
    total_meses_experiencia_publica: int
    total_meses_experiencia_privada: int
    nivel_educativo_maximo: Optional[NivelEducativo]


# ── Helpers ────────────────────────────────────────────────────────────

def calcular_meses_sin_solapamiento(experiencias: list[ExperienciaLaboral]) -> int:
    """Calcula meses totales de experiencia fusionando intervalos solapados."""
    if not experiencias:
        return 0

    today = date.today()
    intervals = sorted(
        [(e.fecha_desde, e.fecha_hasta or today) for e in experiencias],
        key=lambda x: x[0],
    )

    merged: list[tuple[date, date]] = [intervals[0]]
    for start, end in intervals[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))

    total_meses = 0
    for start, end in merged:
        total_meses += (end.year - start.year) * 12 + (end.month - start.month)
    return total_meses
