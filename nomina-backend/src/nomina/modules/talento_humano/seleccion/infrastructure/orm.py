"""Selección — ORM models."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Index, Numeric, String, Text, Boolean, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from .....shared.database import Base


class ConvocatoriaModel(Base):
    __tablename__ = "convocatoria"
    __table_args__ = (
        Index("ix_conv_tenant", "tenant_id"),
        Index("ix_conv_estado", "tenant_id", "estado"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    cargo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("cargo.id"), nullable=False)
    dependencia_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    requisitos_texto: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_apertura: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_cierre: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="abierta")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PostulanteModel(Base):
    __tablename__ = "postulante"
    __table_args__ = (
        UniqueConstraint("convocatoria_id", "cedula", name="uq_postulante_conv_cedula"),
        Index("ix_postulante_conv", "convocatoria_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    convocatoria_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("convocatoria.id"), nullable=False)
    cedula: Mapped[str] = mapped_column(String(20), nullable=False)
    nombres: Mapped[str] = mapped_column(String(120), nullable=False)
    apellidos: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)
    es_interno: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    seleccionado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CriterioEvaluacionModel(Base):
    __tablename__ = "criterio_evaluacion"
    __table_args__ = (Index("ix_criterio_conv", "convocatoria_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    convocatoria_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("convocatoria.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    peso_porcentual: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    puntaje_maximo: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)


class EvaluacionPostulanteModel(Base):
    __tablename__ = "evaluacion_postulante"
    __table_args__ = (
        UniqueConstraint("postulante_id", "criterio_id", name="uq_eval_post_crit"),
        Index("ix_eval_postulante", "postulante_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    postulante_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("postulante.id"), nullable=False)
    criterio_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("criterio_evaluacion.id"), nullable=False)
    puntaje: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
