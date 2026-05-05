"""Organigrama — ORM model."""
from __future__ import annotations
from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column
from .....shared.database import Base

class DependenciaModel(Base):
    __tablename__ = "dependencia"
    __table_args__ = (
        UniqueConstraint("tenant_id", "codigo", name="uq_dep_codigo"),
        Index("ix_dep_tenant", "tenant_id"),
        Index("ix_dep_parent", "parent_id"),
    )
    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    codigo: Mapped[str] = mapped_column(String(20), nullable=False)
    sigla: Mapped[str | None] = mapped_column(String(20), nullable=True)
    nivel: Mapped[str] = mapped_column(String(20), nullable=False)
    tipo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    parent_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("dependencia.id"), nullable=True)
    centro_costo_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    sede_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    responsable_vinc_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="activo")
    orden: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
