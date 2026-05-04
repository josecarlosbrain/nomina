"""ORM M33 — Migración: config LLM, sesiones, mensajes."""
from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, String, Text, select, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PgUUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from ....shared.database import Base


class ConfigLLMModel(Base):
    __tablename__ = "config_llm"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), nullable=True)
    proveedor: Mapped[str] = mapped_column(String(30), nullable=False, default="openai")
    api_key: Mapped[str] = mapped_column(String(500), nullable=False)
    modelo: Mapped[str] = mapped_column(String(100), nullable=False, default="gpt-4o")
    endpoint: Mapped[str | None] = mapped_column(String(500), nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class SesionMigracionModel(Base):
    __tablename__ = "sesion_migracion"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVA")
    paso_actual: Mapped[str] = mapped_column(String(30), nullable=False, default="INICIO")
    archivo_nombre: Mapped[str | None] = mapped_column(String(500), nullable=True)
    archivo_ruta: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    mapeo_columnas: Mapped[dict] = mapped_column(JSONB, default=dict)
    conceptos_detectados: Mapped[list] = mapped_column(JSONB, default=list)
    resumen: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MensajeMigracionModel(Base):
    __tablename__ = "mensaje_migracion"

    id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), primary_key=True, default=uuid4)
    sesion_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), nullable=False)
    rol: Mapped[str] = mapped_column(String(10), nullable=False)
    contenido: Mapped[str] = mapped_column(Text, nullable=False)
    extra_data: Mapped[dict] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
