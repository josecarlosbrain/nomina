"""Planta de Cargos — ORM models."""
from __future__ import annotations
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4
from sqlalchemy import Date, DateTime, Index, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column
from .....shared.database import Base

class GradoSalarialModel(Base):
    __tablename__ = "grado_salarial"
    __table_args__ = (Index("ix_grado_tenant", "tenant_id"), Index("ix_grado_vigencia", "tenant_id", "vigencia_desde"))
    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nivel: Mapped[str] = mapped_column(String(30), nullable=False)
    grado: Mapped[str] = mapped_column(String(10), nullable=False)
    denominacion: Mapped[str] = mapped_column(String(200), nullable=False)
    asignacion_basica: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    vigencia_desde: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class ClasificacionEmpleoModel(Base):
    __tablename__ = "clasificacion_empleo"
    __table_args__ = (Index("ix_clasif_tenant", "tenant_id"),)
    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    codigo: Mapped[str] = mapped_column(String(30), nullable=False)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    naturaleza: Mapped[str] = mapped_column(String(30), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class NomenclaturaDafpModel(Base):
    __tablename__ = "nomenclatura_dafp"
    __table_args__ = (Index("ix_dafp_tenant", "tenant_id"),)
    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    denominacion: Mapped[str] = mapped_column(String(200), nullable=False)
    nivel: Mapped[str | None] = mapped_column(String(30), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
