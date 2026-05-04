"""Evaluación de Desempeño — ORM models."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from .....shared.database import Base


class PeriodoEvaluacionModel(Base):
    __tablename__ = "periodo_evaluacion"
    __table_args__ = (Index("ix_periodo_eval_tenant", "tenant_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="configuracion")
    peso_compromisos: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("70"))
    peso_competencias: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False, default=Decimal("30"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EscalaCalificacionModel(Base):
    __tablename__ = "escala_calificacion"
    __table_args__ = (Index("ix_escala_periodo", "periodo_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("periodo_evaluacion.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    rango_min: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    rango_max: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)


class CompromisoLaboralModel(Base):
    __tablename__ = "compromiso_laboral"
    __table_args__ = (Index("ix_compromiso_periodo_vinc", "periodo_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("periodo_evaluacion.id"), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    peso_porcentual: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    meta: Mapped[str] = mapped_column(Text, nullable=False)
    indicador: Mapped[str | None] = mapped_column(String(200), nullable=True)
    avance_porcentual: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    observaciones_seguimiento: Mapped[str | None] = mapped_column(Text, nullable=True)
    resultado_puntaje: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    observaciones_resultado: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class EvidenciaCompromisoModel(Base):
    __tablename__ = "evidencia_compromiso"
    __table_args__ = (Index("ix_evidencia_compromiso", "compromiso_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    compromiso_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("compromiso_laboral.id"), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    adjunto_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CompetenciaEvaluacionModel(Base):
    __tablename__ = "competencia_evaluacion"
    __table_args__ = (Index("ix_comp_eval_periodo_vinc", "periodo_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("periodo_evaluacion.id"), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False)
    competencia_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("competencia.id"), nullable=False)
    puntaje: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CalificacionDesempenoModel(Base):
    __tablename__ = "calificacion_desempeno"
    __table_args__ = (Index("ix_calificacion_periodo_vinc", "periodo_id", "vinculacion_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    periodo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("periodo_evaluacion.id"), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False)
    puntaje_compromisos: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    puntaje_competencias: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    puntaje_total: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    nivel: Mapped[str] = mapped_column(String(50), nullable=False)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    evaluador_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
