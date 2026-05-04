"""Expediente Digital — ORM models."""
from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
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


class DocumentoExpedienteModel(Base):
    __tablename__ = "expediente_digital"
    __table_args__ = (
        Index("ix_exp_vinculacion", "tenant_id", "vinculacion_id"),
        Index("ix_exp_tipo", "tenant_id", "tipo_documento"),
        Index("ix_exp_fecha", "tenant_id", "fecha_documento"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False)
    tipo_documento: Mapped[str] = mapped_column(String(30), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_documento: Mapped[date] = mapped_column(Date, nullable=False)
    s3_key: Mapped[str] = mapped_column(String(500), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), nullable=False)
    tamano_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    usuario_upload_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class VinculacionDocumentoModel(Base):
    __tablename__ = "vinculacion_documento"
    __table_args__ = (
        UniqueConstraint("documento_id", "entidad_tipo", "entidad_id", name="uq_vinc_doc"),
        Index("ix_vinc_doc_doc", "documento_id"),
        Index("ix_vinc_doc_ent", "entidad_tipo", "entidad_id"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    documento_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("expediente_digital.id"), nullable=False)
    entidad_tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    entidad_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
