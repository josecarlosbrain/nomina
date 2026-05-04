"""Situaciones Administrativas — ORM model.

Extends the encargo table with new columns for situaciones administrativas.
Uses a separate table to avoid breaking M03's existing schema.
"""
from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from .....shared.database import Base


class SituacionAdministrativaModel(Base):
    __tablename__ = "situacion_administrativa"
    __table_args__ = (
        Index("ix_sit_admin_tenant_vinc", "tenant_id", "vinculacion_id"),
        Index("ix_sit_admin_estado", "tenant_id", "estado"),
        Index("ix_sit_admin_tipo", "tenant_id", "tipo"),
        Index("ix_sit_admin_fecha", "tenant_id", "fecha_inicio", "fecha_fin"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False,
    )
    tipo: Mapped[str] = mapped_column(String(30), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    acto_administrativo: Mapped[str | None] = mapped_column(String(200), nullable=True)
    motivo: Mapped[str | None] = mapped_column(Text, nullable=True)
    decreto_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="solicitada")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False,
    )
