"""Manuales de Funciones — ORM models."""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from .....shared.database import Base


class ManualFuncionesModel(Base):
    __tablename__ = "manual_funciones"
    __table_args__ = (
        Index("ix_manual_cargo", "tenant_id", "cargo_id"),
        Index("ix_manual_version", "cargo_id", "version"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    cargo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("cargo.id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    proposito: Mapped[str] = mapped_column(Text, nullable=False)
    contribuciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    conocimientos_basicos: Mapped[str | None] = mapped_column(Text, nullable=True)
    conocimientos_esenciales: Mapped[str | None] = mapped_column(Text, nullable=True)
    codigo_dafp: Mapped[str | None] = mapped_column(String(20), nullable=True)
    denominacion_dafp: Mapped[str | None] = mapped_column(String(200), nullable=True)
    grado: Mapped[str | None] = mapped_column(String(20), nullable=True)
    nivel_jerarquico: Mapped[str | None] = mapped_column(String(30), nullable=True)
    acto_tipo: Mapped[str | None] = mapped_column(String(30), nullable=True)
    acto_numero: Mapped[str | None] = mapped_column(String(50), nullable=True)
    acto_fecha: Mapped[date | None] = mapped_column(Date, nullable=True)
    vigencia_desde: Mapped[date | None] = mapped_column(Date, nullable=True)
    es_borrador: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class FuncionCargoModel(Base):
    __tablename__ = "funcion_cargo"
    __table_args__ = (Index("ix_funcion_manual", "manual_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    manual_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("manual_funciones.id"), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    orden: Mapped[int] = mapped_column(Integer, nullable=False)


class CompetenciaCargoModel(Base):
    __tablename__ = "competencia_cargo"
    __table_args__ = (Index("ix_comp_cargo_manual", "manual_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    manual_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("manual_funciones.id"), nullable=False)
    competencia_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("competencia.id"), nullable=False)
    nivel_dominio: Mapped[str] = mapped_column(String(20), nullable=False)


class RequisitoCargoModel(Base):
    __tablename__ = "requisito_cargo"
    __table_args__ = (Index("ix_requisito_manual", "manual_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    manual_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("manual_funciones.id"), nullable=False)
    nivel_educativo_minimo_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("nivel_educativo.id"), nullable=False)
    areas_conocimiento: Mapped[list[str]] = mapped_column(ARRAY(String(100)), nullable=False, default=list)
    experiencia_minima_meses: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    tipo_experiencia: Mapped[str] = mapped_column(String(20), nullable=False, default="cualquiera")


class EquivalenciaRequisitoModel(Base):
    __tablename__ = "equivalencia_requisito"
    __table_args__ = (Index("ix_equiv_manual", "manual_id"),)

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    manual_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("manual_funciones.id"), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    meses_experiencia: Mapped[int] = mapped_column(Integer, nullable=False)
    tipo_experiencia: Mapped[str] = mapped_column(String(20), nullable=False)
    nivel_educativo_equivalente_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("nivel_educativo.id"), nullable=False)
