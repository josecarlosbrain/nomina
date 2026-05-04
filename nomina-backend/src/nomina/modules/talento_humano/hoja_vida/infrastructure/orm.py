"""ORM models — Hoja de Vida + NivelEducativo."""
from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from .....shared.database import Base


class NivelEducativoModel(Base):
    __tablename__ = "nivel_educativo"
    __table_args__ = (
        UniqueConstraint("tenant_id", "nombre", name="uq_nivel_edu_nombre"),
        UniqueConstraint("tenant_id", "orden", name="uq_nivel_edu_orden"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False, index=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FormacionAcademicaModel(Base):
    __tablename__ = "formacion_academica"
    __table_args__ = (
        Index("ix_formacion_persona", "tenant_id", "persona_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    persona_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("empleado_persona.id"), nullable=False)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False)
    institucion: Mapped[str] = mapped_column(String(200), nullable=False)
    fecha_grado: Mapped[date | None] = mapped_column(Date, nullable=True)
    nivel_educativo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("nivel_educativo.id"), nullable=False)
    snies: Mapped[str | None] = mapped_column(String(20), nullable=True)
    modalidad: Mapped[str | None] = mapped_column(String(20), nullable=True)
    duracion_semestres: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pais: Mapped[str] = mapped_column(String(100), nullable=False, default="Colombia")
    adjunto_diploma_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    en_curso: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class ExperienciaLaboralModel(Base):
    __tablename__ = "experiencia_laboral"
    __table_args__ = (
        Index("ix_experiencia_persona", "tenant_id", "persona_id"),
        CheckConstraint("fecha_hasta IS NULL OR fecha_hasta > fecha_desde", name="ck_exp_fechas"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    persona_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("empleado_persona.id"), nullable=False)
    cargo: Mapped[str] = mapped_column(String(200), nullable=False)
    entidad: Mapped[str] = mapped_column(String(200), nullable=False)
    funciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_desde: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    tipo: Mapped[str] = mapped_column(String(20), nullable=False)
    es_actual: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class TarjetaProfesionalModel(Base):
    __tablename__ = "tarjeta_profesional"
    __table_args__ = (
        UniqueConstraint("tenant_id", "numero", name="uq_tarjeta_numero"),
        Index("ix_tarjeta_persona", "tenant_id", "persona_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    persona_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("empleado_persona.id"), nullable=False)
    numero: Mapped[str] = mapped_column(String(50), nullable=False)
    entidad_expedidora: Mapped[str] = mapped_column(String(200), nullable=False)
    fecha_expedicion: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CompetenciaEmpleadoModel(Base):
    __tablename__ = "competencia_empleado"
    __table_args__ = (
        UniqueConstraint("tenant_id", "persona_id", "competencia_id", name="uq_comp_persona"),
        Index("ix_comp_persona", "tenant_id", "persona_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    persona_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("empleado_persona.id"), nullable=False)
    competencia_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nivel_dominio: Mapped[str] = mapped_column(String(20), nullable=False)
    certificacion_asociada_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CertificacionEmpleadoModel(Base):
    __tablename__ = "certificacion_empleado"
    __table_args__ = (
        Index("ix_cert_persona", "tenant_id", "persona_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    persona_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("empleado_persona.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    entidad_certificadora: Mapped[str] = mapped_column(String(200), nullable=False)
    fecha_obtencion: Mapped[date] = mapped_column(Date, nullable=False)
    vigencia_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)
    adjunto_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
