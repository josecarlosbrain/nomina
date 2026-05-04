"""ORM model para audit_log. Particionado mensual + RLS + append-only.

La definición declarativa cubre el shape de columnas; las características
postgres-específicas (particionamiento, trigger, política RLS) viven en
la migration Alembic 0001.
"""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class AuditLogModel(Base):
    __tablename__ = "audit_log"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True, index=True)
    tabla_afectada: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    registro_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False, index=True)
    accion: Mapped[str] = mapped_column(String(20), nullable=False)
    usuario_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    valores_antes: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    valores_despues: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    audit_metadata: Mapped[dict] = mapped_column("metadata", JSONB, nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
