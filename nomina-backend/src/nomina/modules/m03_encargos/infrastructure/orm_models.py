"""ORM M03 — Encargos."""
from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class EncargoModel(Base):
    __tablename__ = "encargo"
    __table_args__ = (
        Index("ix_encargo_tenant_vinc", "tenant_id", "vinculacion_id"),
        Index("ix_encargo_estado", "tenant_id", "estado"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    cargo_titular_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("cargo.id"), nullable=False
    )
    cargo_encargo_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("cargo.id"), nullable=False
    )
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date] = mapped_column(Date, nullable=False)
    acto_administrativo: Mapped[str] = mapped_column(String(200), nullable=False)
    estado: Mapped[str] = mapped_column(String(15), nullable=False, default="VIGENTE")
    motivo_revocacion: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
