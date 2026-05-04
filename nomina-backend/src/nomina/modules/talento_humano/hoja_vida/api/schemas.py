"""Hoja de Vida — Pydantic schemas."""
from __future__ import annotations

from datetime import date
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from ..domain.entities import EstadoCumplimiento, Modalidad, NivelDominio, TipoExperiencia


# ── NivelEducativo ─────────────────────────────────────────────────────

class NivelEducativoIn(BaseModel):
    nombre: str = Field(..., max_length=100)
    orden: int = Field(..., ge=1)
    activo: bool = True


class NivelEducativoOut(BaseModel):
    id: UUID
    nombre: str
    orden: int
    activo: bool


# ── Formacion ──────────────────────────────────────────────────────────

class FormacionIn(BaseModel):
    titulo: str = Field(..., max_length=200)
    institucion: str = Field(..., max_length=200)
    nivel_educativo_id: UUID
    fecha_grado: Optional[date] = None
    snies: Optional[str] = Field(None, max_length=20)
    modalidad: Optional[Modalidad] = None
    duracion_semestres: Optional[int] = Field(None, ge=1)
    pais: str = Field("Colombia", max_length=100)


class FormacionOut(BaseModel):
    id: UUID
    persona_id: UUID
    titulo: str
    institucion: str
    nivel_educativo_id: UUID
    fecha_grado: Optional[date]
    snies: Optional[str]
    modalidad: Optional[Modalidad]
    duracion_semestres: Optional[int]
    pais: str
    adjunto_diploma_key: Optional[str]
    en_curso: bool


# ── Experiencia ────────────────────────────────────────────────────────

class ExperienciaIn(BaseModel):
    cargo: str = Field(..., max_length=200)
    entidad: str = Field(..., max_length=200)
    tipo: TipoExperiencia
    fecha_desde: date
    fecha_hasta: Optional[date] = None
    funciones: Optional[str] = None


class ExperienciaOut(BaseModel):
    id: UUID
    persona_id: UUID
    cargo: str
    entidad: str
    tipo: TipoExperiencia
    fecha_desde: date
    fecha_hasta: Optional[date]
    funciones: Optional[str]
    es_actual: bool
    meses: int = 0


# ── Tarjeta Profesional ───────────────────────────────────────────────

class TarjetaIn(BaseModel):
    numero: str = Field(..., max_length=50)
    entidad_expedidora: str = Field(..., max_length=200)
    fecha_expedicion: date
    vigencia_hasta: Optional[date] = None


class TarjetaOut(BaseModel):
    id: UUID
    persona_id: UUID
    numero: str
    entidad_expedidora: str
    fecha_expedicion: date
    vigencia_hasta: Optional[date]
    vencida: bool = False


# ── Competencia ────────────────────────────────────────────────────────

class CompetenciaEmpleadoIn(BaseModel):
    competencia_id: UUID
    nivel_dominio: NivelDominio
    certificacion_asociada_id: Optional[UUID] = None


class CompetenciaEmpleadoOut(BaseModel):
    id: UUID
    persona_id: UUID
    competencia_id: UUID
    nivel_dominio: NivelDominio
    certificacion_asociada_id: Optional[UUID]


# ── Certificacion ─────────────────────────────────────────────────────

class CertificacionIn(BaseModel):
    nombre: str = Field(..., max_length=200)
    entidad_certificadora: str = Field(..., max_length=200)
    fecha_obtencion: date
    vigencia_hasta: Optional[date] = None


class CertificacionOut(BaseModel):
    id: UUID
    persona_id: UUID
    nombre: str
    entidad_certificadora: str
    fecha_obtencion: date
    vigencia_hasta: Optional[date]
    vencida: bool = False


# ── Hoja de Vida Completa ─────────────────────────────────────────────

class HojaVidaCompletaOut(BaseModel):
    persona_id: UUID
    nombres: str
    apellidos: str
    cedula: str
    foto_url: Optional[str]
    formacion: list[FormacionOut]
    experiencia: list[ExperienciaOut]
    tarjeta_profesional: Optional[TarjetaOut]
    competencias: list[CompetenciaEmpleadoOut]
    certificaciones: list[CertificacionOut]
    total_meses_experiencia: int
    total_meses_experiencia_publica: int
    total_meses_experiencia_privada: int
    nivel_educativo_maximo: Optional[NivelEducativoOut]


# ── Cumplimiento ──────────────────────────────────────────────────────

class BrechaOut(BaseModel):
    tipo: str
    requerido: str
    actual: str
    detalle: str


class CumplimientoOut(BaseModel):
    estado: EstadoCumplimiento
    brechas: list[BrechaOut]
    equivalencias_aplicadas: list[dict]
