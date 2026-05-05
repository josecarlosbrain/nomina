"""Workflow — ORM models."""
from __future__ import annotations
from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime, Index, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column
from .....shared.database import Base

class WorkflowDefinicionModel(Base):
    __tablename__ = "workflow_definicion"
    __table_args__ = (Index("ix_wf_def_tenant", "tenant_id"),)
    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    entidad_tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    estados: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    transiciones: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class WorkflowInstanciaModel(Base):
    __tablename__ = "workflow_instancia"
    __table_args__ = (Index("ix_wf_inst_entidad", "entidad_tipo", "entidad_id"),)
    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    definicion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    entidad_tipo: Mapped[str] = mapped_column(String(50), nullable=False)
    entidad_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    estado_actual: Mapped[str] = mapped_column(String(50), nullable=False)
    historial: Mapped[dict] = mapped_column(JSONB, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
