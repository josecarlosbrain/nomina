"""ORM M04 — Historia Laboral."""
from __future__ import annotations

from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Date, DateTime, ForeignKey, Index, String, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class SegmentoHistoriaModel(Base):
    __tablename__ = "segmento_historia"
    __table_args__ = (
        Index("ix_segh_tenant_vinc", "tenant_id", "vinculacion_id"),
        Index("ix_segh_fecha", "tenant_id", "vinculacion_id", "fecha_inicio"),
    )

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    vinculacion_id: Mapped[UUID] = mapped_column(
        PgUUID(as_uuid=True), ForeignKey("vinculacion.id"), nullable=False
    )
    tipo: Mapped[str] = mapped_column(String(30), nullable=False)
    fecha_inicio: Mapped[date] = mapped_column(Date, nullable=False)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    observacion: Mapped[str] = mapped_column(String(500), nullable=False, server_default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
